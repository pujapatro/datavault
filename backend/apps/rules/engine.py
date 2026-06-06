"""Data-quality rule engine.

Evaluates each enabled DQRule for a datasource against a freshly profiled run
(and the underlying DataFrame). Persists a RuleResult per rule and auto-creates
an Incident for failures whose severity is critical or high.
"""
from __future__ import annotations

from datetime import timedelta

import numpy as np
import pandas as pd
from django.utils import timezone

from apps.incidents.models import Incident
from apps.profiling.models import ColumnProfile, ProfilingRun
from apps.rules.models import DQRule, RuleResult

_SEVERITY_TO_PRIORITY = {
    "critical": Incident.Severity.P1,
    "high": Incident.Severity.P2,
    "medium": Incident.Severity.P3,
    "low": Incident.Severity.P4,
}
_SLA_HOURS = {"critical": 4, "high": 12, "medium": 48, "low": 120}


def _column_profile(run: ProfilingRun, column: str) -> ColumnProfile | None:
    return run.column_profiles.filter(column_name=column).first()


def _evaluate(rule: DQRule, run: ProfilingRun, df: pd.DataFrame) -> dict:
    """Return {passed, actual, threshold, message} for a single rule."""
    col = rule.column_name
    threshold = rule.threshold
    series = df[col] if (col and col in df.columns) else None

    if rule.rule_type == DQRule.RuleType.NULL_RATE:
        prof = _column_profile(run, col)
        actual = prof.null_rate if prof else (
            float(series.isna().mean()) if series is not None else 0.0
        )
        passed = actual <= (threshold if threshold is not None else 0.05)
        return _r(passed, actual, threshold, f"Null rate {actual:.3f} exceeds {threshold}")

    if rule.rule_type == DQRule.RuleType.OUTLIER_RATE:
        if series is None:
            return _r(True, 0.0, threshold, "Column not present")
        numeric = pd.to_numeric(series, errors="coerce").dropna()
        if numeric.empty or numeric.std() == 0:
            return _r(True, 0.0, threshold, "No variance")
        z = np.abs((numeric - numeric.mean()) / numeric.std())
        actual = float((z > 3).mean())
        passed = actual <= (threshold if threshold is not None else 0.01)
        return _r(passed, actual, threshold, f"Outlier rate {actual:.3f} exceeds {threshold}")

    if rule.rule_type == DQRule.RuleType.UNIQUENESS:
        prof = _column_profile(run, col)
        actual = prof.cardinality_ratio if prof else (
            float(series.nunique() / len(series)) if series is not None and len(series) else 0.0
        )
        passed = actual >= (threshold if threshold is not None else 0.99)
        return _r(passed, actual, threshold, f"Uniqueness {actual:.3f} below {threshold}")

    if rule.rule_type == DQRule.RuleType.RANGE:
        if series is None:
            return _r(True, 0.0, threshold, "Column not present")
        numeric = pd.to_numeric(series, errors="coerce").dropna()
        lo = rule.sql_assertion  # reuse field: "min,max" string when provided
        mn, mx = _parse_range(lo)
        out_of_range = ((numeric < mn) | (numeric > mx)).mean() if len(numeric) else 0.0
        actual = float(out_of_range)
        passed = actual <= (threshold if threshold is not None else 0.0)
        return _r(passed, actual, threshold, f"{actual:.3f} of values out of [{mn},{mx}]")

    if rule.rule_type == DQRule.RuleType.FRESHNESS:
        # Hours since the run; threshold = max acceptable age in hours.
        age_hours = (timezone.now() - run.run_at).total_seconds() / 3600.0
        passed = age_hours <= (threshold if threshold is not None else 24)
        return _r(passed, age_hours, threshold, f"Data is {age_hours:.1f}h old")

    if rule.rule_type == DQRule.RuleType.CUSTOM_SQL:
        return _evaluate_custom_sql(rule, df)

    if rule.rule_type == DQRule.RuleType.REFERENTIAL:
        # Without a second dataset we validate non-null foreign keys as a proxy.
        if series is None:
            return _r(True, 0.0, threshold, "Column not present")
        actual = float(series.isna().mean())
        passed = actual <= (threshold if threshold is not None else 0.0)
        return _r(passed, actual, threshold, f"{actual:.3f} unmatched (null) references")

    return _r(True, None, threshold, "Unknown rule type — skipped")


def _evaluate_custom_sql(rule: DQRule, df: pd.DataFrame) -> dict:
    """Run a pandas .query() assertion. The assertion describes the *failing* rows."""
    assertion = (rule.sql_assertion or "").strip()
    if not assertion:
        return _r(True, 0.0, rule.threshold, "Empty assertion")
    try:
        failing = df.query(assertion)
        actual = float(len(failing) / len(df)) if len(df) else 0.0
    except Exception as exc:  # noqa: BLE001
        return _r(False, None, rule.threshold, f"Assertion error: {exc}")
    passed = actual <= (rule.threshold if rule.threshold is not None else 0.0)
    return _r(passed, actual, rule.threshold, f"{actual:.3f} of rows match failing condition")


def _parse_range(text):
    try:
        lo, hi = (text or "").split(",")
        return float(lo), float(hi)
    except (ValueError, AttributeError):
        return float("-inf"), float("inf")


def _r(passed, actual, threshold, message):
    return {
        "passed": passed,
        "actual": float(actual) if actual is not None else None,
        "threshold": float(threshold) if threshold is not None else None,
        "message": "" if passed else message,
    }


def run_rules(datasource_id: int, run: ProfilingRun, df: pd.DataFrame) -> dict:
    """Evaluate all enabled rules. Returns {passed, failed, incidents_created}."""
    rules = DQRule.objects.filter(datasource_id=datasource_id, is_enabled=True)
    passed = failed = incidents_created = 0

    for rule in rules:
        outcome = _evaluate(rule, run, df)
        RuleResult.objects.create(
            rule=rule,
            profiling_run=run,
            passed=outcome["passed"],
            actual_value=outcome["actual"],
            threshold_value=outcome["threshold"],
            failure_message=outcome["message"],
        )
        if outcome["passed"]:
            passed += 1
            continue
        failed += 1
        if rule.severity in ("critical", "high"):
            incidents_created += _open_incident(rule, run)

    return {"passed": passed, "failed": failed, "incidents_created": incidents_created}


def _open_incident(rule: DQRule, run: ProfilingRun) -> int:
    last_result = RuleResult.objects.filter(rule=rule, profiling_run=run).first()
    Incident.objects.create(
        datasource_id=rule.datasource_id,
        title=f"DQ rule failed: {rule.name}",
        description=(
            f"Rule '{rule.name}' ({rule.get_rule_type_display()}) failed on column "
            f"'{rule.column_name}'. {last_result.failure_message if last_result else ''}"
        ),
        severity=_SEVERITY_TO_PRIORITY.get(rule.severity, Incident.Severity.P3),
        status=Incident.Status.OPEN,
        sla_deadline=timezone.now() + timedelta(hours=_SLA_HOURS.get(rule.severity, 48)),
        rule_result=last_result,
    )
    return 1
