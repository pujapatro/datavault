"""Snowflake connector — fully written, gracefully handles missing credentials.

Checks for SNOWFLAKE_* env vars first. If any are missing it raises a clear
ConnectorError (shown as a red banner in the UI) instead of crashing. The
snowflake package is imported lazily so a missing package never breaks the app.
Results are cached to a local parquet file to avoid repeated warehouse charges.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Tuple

import pandas as pd

from .base import ConnectorError, schema_from_dataframe

_REQUIRED_ENV = [
    "SNOWFLAKE_ACCOUNT",
    "SNOWFLAKE_USER",
    "SNOWFLAKE_PASSWORD",
    "SNOWFLAKE_WAREHOUSE",
    "SNOWFLAKE_DATABASE",
    "SNOWFLAKE_SCHEMA",
]


def _credentials_present() -> list:
    return [k for k in _REQUIRED_ENV if not os.environ.get(k)]


def ingest(config: dict, datasource_id: int) -> Tuple[pd.DataFrame, dict]:
    missing = _credentials_present()
    if missing:
        raise ConnectorError(
            "Snowflake credentials not configured. Add "
            "SNOWFLAKE_ACCOUNT, SNOWFLAKE_USER, SNOWFLAKE_PASSWORD, "
            "SNOWFLAKE_WAREHOUSE, SNOWFLAKE_DATABASE, SNOWFLAKE_SCHEMA "
            "to your .env file."
        )

    query = config.get("query")
    table = config.get("table")
    if not query and not table:
        raise ConnectorError("Provide a 'table' or 'query' for the Snowflake source.")
    if not query:
        query = f"SELECT * FROM {table}"

    # Lazy import — never breaks the app if the package isn't installed.
    try:
        import snowflake.connector  # type: ignore
    except ImportError as exc:
        raise ConnectorError(
            "snowflake-connector-python is not installed. "
            "Run: pip install snowflake-connector-python"
        ) from exc

    conn = None
    try:
        conn = snowflake.connector.connect(
            account=os.environ["SNOWFLAKE_ACCOUNT"],
            user=os.environ["SNOWFLAKE_USER"],
            password=os.environ["SNOWFLAKE_PASSWORD"],
            warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],
            database=os.environ["SNOWFLAKE_DATABASE"],
            schema=os.environ["SNOWFLAKE_SCHEMA"],
            role=os.environ.get("SNOWFLAKE_ROLE"),
            login_timeout=15,
        )
        cur = conn.cursor()
        cur.execute(query)
        df = cur.fetch_pandas_all() if hasattr(cur, "fetch_pandas_all") else \
            pd.DataFrame(cur.fetchall(), columns=[c[0] for c in cur.description])
    except ConnectorError:
        raise
    except Exception as exc:  # noqa: BLE001
        raise ConnectorError(f"Snowflake ingestion failed: {exc}") from exc
    finally:
        if conn is not None:
            conn.close()

    # Cache to parquet.
    try:
        cache_dir = Path(os.environ.get("DATAVAULT_CACHE_DIR", "/tmp/datavault_cache"))
        cache_dir.mkdir(parents=True, exist_ok=True)
        df.to_parquet(cache_dir / f"{datasource_id}.parquet", index=False)
    except Exception:  # noqa: BLE001 - caching is best-effort
        pass

    return df, schema_from_dataframe(df)
