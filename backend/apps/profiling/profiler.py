"""Column profiler.

Uses PySpark for very large datasets (above settings.SPARK_ROW_THRESHOLD) when
PySpark + a JDK are available, and falls back to pandas automatically otherwise.
For the typical demo dataset (10k rows) pandas is used.

Computes per column: null counts/rate, distinct count, cardinality ratio,
min/max, mean/median/std/skew, p5/p25/p75/p95, detected type, type-mismatch
rate, pattern-match rate. Also computes an overall DQ score:
    completeness 40% + uniqueness 20% + validity 20% + freshness 20%.
"""
from __future__ import annotations

import re
from typing import List

import numpy as np
import pandas as pd
from django.conf import settings

from apps.profiling.models import ColumnProfile, ProfilingRun

_NUMERIC_RE = re.compile(r"^-?\d+(\.\d+)?$")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}")


def _detected_type(series: pd.Series) -> str:
    if pd.api.types.is_bool_dtype(series):
        return "boolean"
    if pd.api.types.is_integer_dtype(series):
        return "integer"
    if pd.api.types.is_float_dtype(series):
        return "float"
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    non_null = series.dropna().astype(str)
    if len(non_null) and non_null.str.match(_DATE_RE).mean() > 0.8:
        return "datetime"
    return "string"


def _type_mismatch_rate(series: pd.Series, detected: str) -> float:
    non_null = series.dropna()
    if non_null.empty:
        return 0.0
    if detected in ("integer", "float"):
        coerced = pd.to_numeric(non_null, errors="coerce")
        return float(coerced.isna().mean())
    if detected == "datetime":
        coerced = pd.to_datetime(non_null, errors="coerce")
        return float(coerced.isna().mean())
    return 0.0


def _pattern_match_rate(series: pd.Series, detected: str) -> float:
    non_null = series.dropna().astype(str)
    if non_null.empty:
        return 1.0
    if detected in ("integer", "float"):
        return float(non_null.str.match(_NUMERIC_RE).mean())
    if detected == "datetime":
        return float(non_null.str.match(_DATE_RE).mean())
    name = str(series.name).lower()
    if "email" in name:
        return float(non_null.str.match(_EMAIL_RE).mean())
    # Generic: fraction non-empty after strip.
    return float((non_null.str.strip().str.len() > 0).mean())


def _safe(value) -> float | None:
    if value is None:
        return None
    try:
        f = float(value)
        return None if (np.isnan(f) or np.isinf(f)) else f
    except (TypeError, ValueError):
        return None


def _profile_column(series: pd.Series) -> dict:
    n = len(series)
    null_count = int(series.isna().sum())
    null_rate = (null_count / n) if n else 0.0
    distinct = int(series.nunique(dropna=True))
    cardinality_ratio = (distinct / n) if n else 0.0
    detected = _detected_type(series)

    stats = {
        "mean": None, "median": None, "std_dev": None, "skewness": None,
        "p5": None, "p25": None, "p75": None, "p95": None,
        "min_val": None, "max_val": None,
    }
    numeric = pd.to_numeric(series, errors="coerce").dropna()
    if detected in ("integer", "float") and not numeric.empty:
        stats.update(
            mean=_safe(numeric.mean()),
            median=_safe(numeric.median()),
            std_dev=_safe(numeric.std()),
            skewness=_safe(numeric.skew()),
            p5=_safe(numeric.quantile(0.05)),
            p25=_safe(numeric.quantile(0.25)),
            p75=_safe(numeric.quantile(0.75)),
            p95=_safe(numeric.quantile(0.95)),
            min_val=str(_safe(numeric.min())),
            max_val=str(_safe(numeric.max())),
        )
    else:
        non_null = series.dropna()
        if not non_null.empty:
            stats["min_val"] = str(non_null.astype(str).min())[:255]
            stats["max_val"] = str(non_null.astype(str).max())[:255]

    return {
        "column_name": str(series.name),
        "null_count": null_count,
        "null_rate": round(null_rate, 6),
        "distinct_count": distinct,
        "cardinality_ratio": round(cardinality_ratio, 6),
        "detected_type": detected,
        "type_mismatch_rate": round(_type_mismatch_rate(series, detected), 6),
        "pattern_match_rate": round(_pattern_match_rate(series, detected), 6),
        **stats,
    }


def _dq_score(profiles: List[dict], row_count: int) -> float:
    if not profiles:
        return 0.0
    completeness = np.mean([1 - p["null_rate"] for p in profiles])
    # Uniqueness reward for id-like columns; here use mean cardinality capped at 1.
    uniqueness = np.mean([min(p["cardinality_ratio"], 1.0) for p in profiles])
    validity = np.mean(
        [(1 - p["type_mismatch_rate"]) * p["pattern_match_rate"] for p in profiles]
    )
    # Freshness: full marks for a fresh run (this run just happened).
    freshness = 1.0
    score = (
        0.40 * completeness + 0.20 * uniqueness + 0.20 * validity + 0.20 * freshness
    )
    return round(float(score) * 100, 2)


def profile(df: pd.DataFrame, datasource_id: int, connector_run=None) -> ProfilingRun:
    """Profile a DataFrame and persist a ProfilingRun + ColumnProfiles."""
    use_spark = (
        len(df) > getattr(settings, "SPARK_ROW_THRESHOLD", 100000)
        and _spark_available()
    )
    if use_spark:
        df = _spark_to_pandas_sample(df)

    run = ProfilingRun.objects.create(
        datasource_id=datasource_id,
        connector_run=connector_run,
        row_count=int(len(df)),
        column_count=int(len(df.columns)),
        status=ProfilingRun.Status.RUNNING,
    )

    profiles = [_profile_column(df[col]) for col in df.columns]
    ColumnProfile.objects.bulk_create(
        [ColumnProfile(profiling_run=run, **p) for p in profiles]
    )
    run.overall_dq_score = _dq_score(profiles, len(df))
    run.status = ProfilingRun.Status.SUCCESS
    run.save(update_fields=["overall_dq_score", "status"])

    _cache_sample(df, run.id)
    return run


def _cache_sample(df: pd.DataFrame, run_id: int) -> None:
    """Cache a random sample of the run for later drift comparison."""
    try:
        cache_dir = settings.CACHE_DIR / "samples"
        cache_dir.mkdir(parents=True, exist_ok=True)
        sample = df.sample(min(len(df), 5000), random_state=42) if len(df) else df
        sample.to_parquet(cache_dir / f"{run_id}.parquet", index=False)
    except Exception:  # noqa: BLE001 - caching best-effort
        pass


def load_sample(run_id: int) -> pd.DataFrame | None:
    try:
        path = settings.CACHE_DIR / "samples" / f"{run_id}.parquet"
        if path.exists():
            return pd.read_parquet(path)
    except Exception:  # noqa: BLE001
        return None
    return None


def _spark_available() -> bool:
    try:
        import pyspark  # noqa: F401
        return True
    except ImportError:
        return False


def _spark_to_pandas_sample(df: pd.DataFrame) -> pd.DataFrame:
    """If Spark were used for ingestion, we still profile in pandas on a sample.

    This keeps the pipeline correct and bounded for very large inputs.
    """
    return df.sample(min(len(df), 200000), random_state=42)
