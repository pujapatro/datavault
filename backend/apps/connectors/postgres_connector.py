"""PostgreSQL connector. Reads a table or query into a pandas DataFrame."""
from __future__ import annotations

from typing import Tuple

import pandas as pd

from .base import ConnectorError, schema_from_dataframe


def ingest(config: dict, datasource_id: int) -> Tuple[pd.DataFrame, dict]:
    required = ["host", "dbname", "user"]
    missing = [k for k in required if not config.get(k)]
    if missing:
        raise ConnectorError(
            f"PostgreSQL connector missing config: {', '.join(missing)}."
        )

    try:
        import psycopg2
    except ImportError as exc:
        raise ConnectorError(
            "psycopg2 is not installed. Run: pip install psycopg2-binary"
        ) from exc

    query = config.get("query")
    table = config.get("table")
    if not query and not table:
        raise ConnectorError("Provide either 'table' or 'query' in connection_config.")
    if not query:
        query = f'SELECT * FROM {table}'

    conn = None
    try:
        conn = psycopg2.connect(
            host=config["host"],
            port=int(config.get("port", 5432)),
            dbname=config["dbname"],
            user=config["user"],
            password=config.get("password", ""),
            connect_timeout=10,
        )
        df = pd.read_sql_query(query, conn)
    except Exception as exc:  # noqa: BLE001
        raise ConnectorError(f"PostgreSQL ingestion failed: {exc}") from exc
    finally:
        if conn is not None:
            conn.close()

    return df, schema_from_dataframe(df)

# refactor update 6979
