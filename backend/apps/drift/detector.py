"""Drift detection + predictive forecasting.

detect_drift(): compares the current profiling run's cached sample against the
previous run's sample. Numeric columns -> KS test (scipy) + PSI; categorical
columns -> Chi-Square + PSI. Creates an Incident on critical drift.

run_forecasts(): fits a forecast on the last 30 runs' null_rate per column.
Uses Prophet when installed, otherwise a robust linear (least-squares) trend.
"""
from __future__ import annotations

from datetime import timedelta
from typing import Optional

import numpy as np
import pandas as pd
from django.utils import timezone

from apps.drift.models import DriftForecast, DriftResult
from apps.incidents.models import Incident
from apps.profiling.models import ColumnProfile, ProfilingRun
from apps.profiling.profiler import load_sample

_PSI_BINS = 10
_NULL_RATE_BREACH = 0.05


# ----------------------------- drift detection -----------------------------
def _psi(expected: np.ndarray, actual: np.ndarray) -> float:
    """Population Stability Index between two numeric arrays."""
    if len(expected) == 0 or len(actual) == 0:
        return 0.0
    quantiles = np.linspace(0, 1, _PSI_BINS + 1)
    cuts = np.unique(np.quantile(expected, quantiles))
    if len(cuts) < 2:
        return 0.0
    e_counts, _ = np.histogram(expected, bins=cuts)
    a_counts, _ = np.histogram(actual, bins=cuts)
    e_pct = np.clip(e_counts / max(e_counts.sum(), 1), 1e-6, None)
    a_pct = np.clip(a_counts / max(a_counts.sum(), 1), 1e-6, None)
    return float(np.sum((a_pct - e_pct) * np.log(a_pct / e_pct)))


def _status_from(ks_p: Optional[float], psi: Optional[float]) -> str:
    psi = psi or 0.0
    if psi >= 0.25 or (ks_p is not None and ks_p < 0.001):
        return DriftResult.DriftStatus.CRITICAL
    if psi >= 0.1 or (ks_p is not None and ks_p < 0.01):
        return DriftResult.DriftStatus.SIGNIFICANT
    if psi >= 0.05 or (ks_p is not None and ks_p < 0.05):
        return DriftResult.DriftStatus.WARNING
    return DriftResult.DriftStatus.NONE


def detect_drift(datasource_id: int, current_run: ProfilingRun) -> dict:
    runs = list(
        ProfilingRun.objects.filter(
            datasource_id=datasource_id, status=ProfilingRun.Status.SUCCESS
        ).order_by("-run_at")[:2]
    )
    result = {"columns_checked": 0, "alerts": 0, "incidents_created": 0}
    if len(runs) < 2:
        return result

    baseline = runs[1]
    cur_df = load_sample(current_run.id)
    base_df = load_sample(baseline.id)
    if cur_df is None or base_df is None:
        return result

    common = [c for c in cur_df.columns if c in base_df.columns]
    from scipy import stats

    for col in common:
        result["columns_checked"] += 1
        ks_stat = ks_p = psi = chi = None

        cur_num = pd.to_numeric(cur_df[col], errors="coerce").dropna()
        base_num = pd.to_numeric(base_df[col], errors="coerce").dropna()
        numeric = len(cur_num) > 0 and len(base_num) > 0 and \
            (len(cur_num) / max(len(cur_df), 1)) > 0.5

        if numeric:
            try:
                ks_stat, ks_p = stats.ks_2samp(base_num.values, cur_num.values)
                ks_stat, ks_p = float(ks_stat), float(ks_p)
            except Exception:  # noqa: BLE001
                pass
            psi = _psi(base_num.values, cur_num.values)
        else:
            cur_cat = cur_df[col].dropna().astype(str)
            base_cat = base_df[col].dropna().astype(str)
            cats = sorted(set(cur_cat.unique()) | set(base_cat.unique()))
            if cats:
                cur_counts = cur_cat.value_counts().reindex(cats, fill_value=0).values
                base_counts = base_cat.value_counts().reindex(cats, fill_value=0).values
                try:
                    expected = base_counts / max(base_counts.sum(), 1) * max(cur_counts.sum(), 1)
                    expected = np.clip(expected, 1e-6, None)
                    chi = float(np.sum((cur_counts - expected) ** 2 / expected))
                except Exception:  # noqa: BLE001
                    pass
                psi = _psi(
                    np.arange(len(cats)).repeat(base_counts.astype(int)),
                    np.arange(len(cats)).repeat(cur_counts.astype(int)),
                )

        status = _status_from(ks_p, psi)
        DriftResult.objects.create(
            datasource_id=datasource_id,
            column_name=col,
            ks_statistic=ks_stat,
            ks_pvalue=ks_p,
            psi_score=psi,
            chi_square_statistic=chi,
            drift_status=status,
            baseline_run=baseline,
            current_run=current_run,
        )
        if status != DriftResult.DriftStatus.NONE:
            result["alerts"] += 1
        if status == DriftResult.DriftStatus.CRITICAL:
            result["incidents_created"] += _open_drift_incident(datasource_id, col, psi)

    return result


def _open_drift_incident(datasource_id: int, column: str, psi: Optional[float]) -> int:
    last = DriftResult.objects.filter(
        datasource_id=datasource_id, column_name=column
    ).first()
    Incident.objects.create(
        datasource_id=datasource_id,
        title=f"Critical drift detected: {column}",
        description=(
            f"Column '{column}' shows critical distribution drift "
            f"(PSI={psi:.3f})." if psi is not None else
            f"Column '{column}' shows critical distribution drift."
        ),
        severity=Incident.Severity.P2,
        status=Incident.Status.OPEN,
        sla_deadline=timezone.now() + timedelta(hours=12),
        drift_result=last,
    )
    return 1


# ----------------------------- forecasting ---------------------------------
def run_forecasts(datasource_id: int, horizon_days: int = 7) -> dict:
    """Forecast null_rate per column from the last 30 runs."""
    runs = list(
        ProfilingRun.objects.filter(
            datasource_id=datasource_id, status=ProfilingRun.Status.SUCCESS
        ).order_by("run_at")[:30]
    )
    created = 0
    if len(runs) < 2:
        return {"forecasts_created": 0}

    profiles = ColumnProfile.objects.filter(profiling_run__in=runs)
    columns = sorted(set(profiles.values_list("column_name", flat=True)))

    for col in columns:
        series = []
        for run in runs:
            cp = next(
                (p for p in profiles if p.profiling_run_id == run.id and p.column_name == col),
                None,
            )
            if cp is not None:
                series.append((run.run_at, cp.null_rate))
        if len(series) < 2:
            continue
        created += _forecast_column(datasource_id, col, series, horizon_days)

    return {"forecasts_created": created}


def _forecast_column(datasource_id, column, series, horizon_days) -> int:
    dates = [d for d, _ in series]
    values = np.array([v for _, v in series], dtype=float)
    last_date = dates[-1]

    predictions = _prophet_forecast(dates, values, horizon_days)
    if predictions is None:
        predictions = _linear_forecast(values, horizon_days)

    DriftForecast.objects.filter(
        datasource_id=datasource_id, column_name=column, metric_name="null_rate"
    ).delete()

    rows = []
    for i, (pred, lower, upper) in enumerate(predictions, start=1):
        pred = max(0.0, float(pred))
        rows.append(
            DriftForecast(
                datasource_id=datasource_id,
                column_name=column,
                metric_name="null_rate",
                forecast_date=(last_date + timedelta(days=i)).date(),
                predicted_value=round(pred, 6),
                lower_bound=round(max(0.0, float(lower)), 6),
                upper_bound=round(float(upper), 6),
                will_breach_threshold=pred > _NULL_RATE_BREACH,
            )
        )
    DriftForecast.objects.bulk_create(rows)
    return len(rows)


def _prophet_forecast(dates, values, horizon_days):
    try:
        from prophet import Prophet
    except Exception:  # noqa: BLE001 - Prophet is optional
        return None
    try:
        df = pd.DataFrame({"ds": [pd.Timestamp(d).tz_localize(None) for d in dates],
                           "y": values})
        model = Prophet(interval_width=0.8, daily_seasonality=False,
                        weekly_seasonality=False, yearly_seasonality=False)
        model.fit(df)
        future = model.make_future_dataframe(periods=horizon_days)
        fc = model.predict(future).tail(horizon_days)
        return list(zip(fc["yhat"], fc["yhat_lower"], fc["yhat_upper"]))
    except Exception:  # noqa: BLE001
        return None


def _linear_forecast(values, horizon_days):
    """Least-squares linear trend with a simple residual-based band."""
    x = np.arange(len(values))
    if len(values) >= 2:
        slope, intercept = np.polyfit(x, values, 1)
    else:
        slope, intercept = 0.0, float(values[-1])
    resid_std = float(np.std(values - (slope * x + intercept))) if len(values) > 2 else \
        float(np.std(values)) or 0.01
    out = []
    for i in range(1, horizon_days + 1):
        pred = slope * (len(values) - 1 + i) + intercept
        out.append((pred, pred - 1.96 * resid_std, pred + 1.96 * resid_std))
    return out

# refactor update 9279
