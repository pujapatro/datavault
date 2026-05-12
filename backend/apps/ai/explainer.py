"""Gemini-powered explanations + weekly summaries.

Calls gemini-1.5-flash when GEMINI_API_KEY is set. When it is not (or the call
fails) a clear, useful templated explanation is returned instead, so the app is
fully functional offline.
"""
from __future__ import annotations

import logging
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)


def _gemini(prompt: str) -> str | None:
    api_key = getattr(settings, "GEMINI_API_KEY", "")
    if not api_key:
        return None
    try:
        import google.generativeai as genai

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(getattr(settings, "GEMINI_MODEL", "gemini-1.5-flash"))
        resp = model.generate_content(prompt)
        return (resp.text or "").strip() or None
    except Exception:  # noqa: BLE001
        logger.exception("Gemini call failed")
        return None


def explain_incident(incident) -> str:
    context = _incident_context(incident)
    prompt = (
        "You are a senior data reliability engineer. In 3-4 short sentences, "
        "explain the likely root cause of this data-quality incident and give one "
        "concrete remediation step. Be specific and avoid generic advice.\n\n"
        f"{context}"
    )
    result = _gemini(prompt)
    if result:
        return result
    return _template_incident(incident, context)


def _incident_context(incident) -> str:
    lines = [
        f"Dataset: {incident.datasource.name} ({incident.datasource.connector_type})",
        f"Title: {incident.title}",
        f"Severity: {incident.get_severity_display()}",
        f"Description: {incident.description}",
    ]
    if incident.rule_result_id:
        rr = incident.rule_result
        lines.append(
            f"Failed rule actual={rr.actual_value} threshold={rr.threshold_value}"
        )
    if incident.drift_result_id:
        dr = incident.drift_result
        lines.append(
            f"Drift column={dr.column_name} PSI={dr.psi_score} KS_p={dr.ks_pvalue}"
        )
    if incident.schema_change_id:
        sc = incident.schema_change
        lines.append(f"Schema change={sc.change_type} on {sc.column_name}")
    return "\n".join(lines)


def _template_incident(incident, context: str) -> str:
    base = (
        f"This {incident.get_severity_display()} incident on "
        f"'{incident.datasource.name}' was raised because a monitored data-quality "
        "signal crossed its configured threshold. "
    )
    if incident.drift_result_id:
        base += (
            "The column's value distribution shifted materially versus the previous "
            "run, which usually points to an upstream source change, a new data "
            "segment, or a transformation regression. Recommended next step: compare "
            "the latest batch against the baseline sample and confirm the upstream "
            "extract did not change."
        )
    elif incident.schema_change_id:
        base += (
            "A breaking schema change (dropped column or type change) was detected, "
            "which can silently break downstream consumers. Recommended next step: "
            "audit dependent dashboards/queries and coordinate the change with owners."
        )
    else:
        base += (
            "Most often this reflects a partial load, an upstream outage, or a parsing "
            "issue. Recommended next step: inspect the most recent ingestion batch for "
            "the affected column and re-run the pipeline once corrected."
        )
    base += "\n\n(Set GEMINI_API_KEY in .env for an AI-generated explanation.)"
    return base


def weekly_report_text(days: int = 7) -> str:
    from apps.drift.models import DriftResult
    from apps.incidents.models import Incident
    from apps.profiling.models import ProfilingRun

    since = timezone.now() - timedelta(days=days)
    incidents = Incident.objects.filter(created_at__gte=since)
    from django.db.models import Avg

    runs = ProfilingRun.objects.filter(run_at__gte=since, status="success")
    avg_dq = runs.aggregate(v=Avg("overall_dq_score"))["v"] or 0.0
    drift = DriftResult.objects.filter(run_at__gte=since).exclude(drift_status="none")

    context = (
        f"Period: last {days} days.\n"
        f"Profiling runs: {runs.count()}, average DQ score: {avg_dq:.1f}/100.\n"
        f"Incidents opened: {incidents.count()} "
        f"(P1={incidents.filter(severity='p1').count()}, "
        f"P2={incidents.filter(severity='p2').count()}).\n"
        f"Drift alerts: {drift.count()}.\n"
    )
    prompt = (
        "Write a concise executive summary (one short paragraph) of this data "
        "reliability week for a leadership audience. Be factual.\n\n" + context
    )
    result = _gemini(prompt)
    if result:
        return result
    return (
        "Executive summary — over the last week the platform completed "
        f"{runs.count()} profiling runs at an average data-quality score of "
        f"{avg_dq:.1f}/100. {incidents.count()} incidents were opened and "
        f"{drift.count()} drift alerts were raised. Overall data health is "
        f"{'strong' if avg_dq >= 85 else 'moderate' if avg_dq >= 70 else 'at risk'}; "
        "review open P1/P2 incidents and confirm upstream sources are stable."
    )

# refactor update 1010
