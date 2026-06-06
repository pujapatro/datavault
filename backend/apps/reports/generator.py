"""Weekly PDF report generator.

Builds an HTML summary of the last 7 days (DQ scores, incidents, drift, top
failing columns) and renders it to PDF. Uses WeasyPrint when available and
falls back to a pure-python ReportLab renderer otherwise, so a PDF is always
produced regardless of native dependencies.
"""
from __future__ import annotations

from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.db.models import Avg
from django.utils import timezone


def _gather(days: int = 7) -> dict:
    from apps.drift.models import DriftResult
    from apps.incidents.models import Incident
    from apps.profiling.models import ColumnProfile, ProfilingRun

    since = timezone.now() - timedelta(days=days)
    runs = ProfilingRun.objects.filter(run_at__gte=since, status="success")
    incidents = Incident.objects.filter(created_at__gte=since)
    drift = DriftResult.objects.filter(run_at__gte=since).exclude(drift_status="none")
    top_failing = (
        ColumnProfile.objects.filter(profiling_run__in=runs)
        .values("column_name")
        .annotate(avg_null=Avg("null_rate"))
        .order_by("-avg_null")[:5]
    )
    return {
        "period_days": days,
        "generated_at": timezone.now().strftime("%Y-%m-%d %H:%M UTC"),
        "run_count": runs.count(),
        "avg_dq": round(runs.aggregate(v=Avg("overall_dq_score"))["v"] or 0.0, 1),
        "incident_count": incidents.count(),
        "p1": incidents.filter(severity="p1").count(),
        "p2": incidents.filter(severity="p2").count(),
        "drift_alerts": drift.count(),
        "top_failing": list(top_failing),
    }


def _html(data: dict, summary_text: str) -> str:
    rows = "".join(
        f"<tr><td>{c['column_name']}</td><td>{c['avg_null']:.3f}</td></tr>"
        for c in data["top_failing"]
    ) or "<tr><td colspan='2'>No columns profiled in period</td></tr>"
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
    body{{font-family:Helvetica,Arial,sans-serif;color:#1f2937;margin:40px;}}
    h1{{color:#4338ca;margin-bottom:0;}} .sub{{color:#6b7280;margin-top:4px;}}
    .cards{{display:flex;gap:16px;margin:24px 0;}}
    .card{{flex:1;border:1px solid #e5e7eb;border-radius:10px;padding:16px;}}
    .num{{font-size:28px;font-weight:700;color:#111827;}}
    table{{width:100%;border-collapse:collapse;margin-top:8px;}}
    th,td{{text-align:left;padding:8px;border-bottom:1px solid #e5e7eb;}}
    .summary{{background:#eef2ff;border-radius:10px;padding:16px;margin:16px 0;}}
    </style></head><body>
    <h1>DataVault — Weekly Data Quality Report</h1>
    <div class="sub">Last {data['period_days']} days · generated {data['generated_at']}</div>
    <div class="cards">
      <div class="card"><div class="num">{data['avg_dq']}</div>Avg DQ Score</div>
      <div class="card"><div class="num">{data['run_count']}</div>Profiling Runs</div>
      <div class="card"><div class="num">{data['incident_count']}</div>Incidents</div>
      <div class="card"><div class="num">{data['drift_alerts']}</div>Drift Alerts</div>
    </div>
    <div class="summary"><strong>Executive summary</strong><br>{summary_text}</div>
    <h3>Top 5 columns by average null rate</h3>
    <table><tr><th>Column</th><th>Avg null rate</th></tr>{rows}</table>
    <p class="sub">P1 incidents: {data['p1']} · P2 incidents: {data['p2']}</p>
    </body></html>"""


def generate_report(days: int = 7) -> str:
    """Generate a weekly PDF and return its filesystem path."""
    from apps.ai.explainer import weekly_report_text

    data = _gather(days)
    summary_text = weekly_report_text(days)
    html = _html(data, summary_text)

    out_dir = Path(settings.MEDIA_ROOT) / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = timezone.now().strftime("%Y%m%d_%H%M%S")
    out_path = out_dir / f"datavault_weekly_{stamp}.pdf"

    if not _render_weasyprint(html, out_path):
        _render_reportlab(data, summary_text, out_path)
    return str(out_path)


def _render_weasyprint(html: str, out_path: Path) -> bool:
    try:
        from weasyprint import HTML
        HTML(string=html).write_pdf(str(out_path))
        return True
    except Exception:  # noqa: BLE001 - WeasyPrint optional / native deps
        return False


def _render_reportlab(data: dict, summary_text: str, out_path: Path) -> None:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.pdfgen import canvas

    c = canvas.Canvas(str(out_path), pagesize=A4)
    width, height = A4
    y = height - 2 * cm
    c.setFont("Helvetica-Bold", 18)
    c.setFillColorRGB(0.26, 0.22, 0.79)
    c.drawString(2 * cm, y, "DataVault — Weekly Data Quality Report")
    y -= 0.8 * cm
    c.setFont("Helvetica", 10)
    c.setFillColorRGB(0.42, 0.45, 0.5)
    c.drawString(2 * cm, y, f"Last {data['period_days']} days · generated {data['generated_at']}")
    y -= 1.2 * cm

    c.setFillColorRGB(0.1, 0.1, 0.1)
    metrics = [
        ("Avg DQ Score", data["avg_dq"]),
        ("Profiling Runs", data["run_count"]),
        ("Incidents", data["incident_count"]),
        ("Drift Alerts", data["drift_alerts"]),
    ]
    for label, value in metrics:
        c.setFont("Helvetica-Bold", 14)
        c.drawString(2 * cm, y, str(value))
        c.setFont("Helvetica", 10)
        c.drawString(5 * cm, y, label)
        y -= 0.7 * cm

    y -= 0.4 * cm
    c.setFont("Helvetica-Bold", 12)
    c.drawString(2 * cm, y, "Executive summary")
    y -= 0.6 * cm
    c.setFont("Helvetica", 9)
    for line in _wrap(summary_text, 95):
        c.drawString(2 * cm, y, line)
        y -= 0.45 * cm

    y -= 0.4 * cm
    c.setFont("Helvetica-Bold", 12)
    c.drawString(2 * cm, y, "Top columns by average null rate")
    y -= 0.6 * cm
    c.setFont("Helvetica", 9)
    for col in data["top_failing"]:
        c.drawString(2 * cm, y, f"{col['column_name']}: {col['avg_null']:.3f}")
        y -= 0.45 * cm

    c.showPage()
    c.save()


def _wrap(text: str, width: int):
    words, line, out = text.split(), "", []
    for w in words:
        if len(line) + len(w) + 1 > width:
            out.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    if line:
        out.append(line)
    return out
