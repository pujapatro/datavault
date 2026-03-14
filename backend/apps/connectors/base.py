"""Connector dispatch + shared types.

Every connector exposes ``ingest(config, datasource_id) -> (DataFrame, schema)``
where ``schema`` is a dict mapping column name -> string dtype. The dispatcher
routes a DataSource to the right connector based on ``connector_type``.
"""
from __future__ import annotations

from typing import Tuple

import pandas as pd


class ConnectorError(Exception):
    """Raised when a connector cannot ingest data. Surfaced to the UI as a banner."""


def schema_from_dataframe(df: pd.DataFrame) -> dict:
    return {str(col): str(dtype) for col, dtype in df.dtypes.items()}


def get_connector(connector_type: str):
    """Return the ``ingest`` callable for a connector type."""
    from . import (
        api_connector,
        csv_connector,
        filesystem_connector,
        postgres_connector,
        s3_connector,
        snowflake_connector,
    )

    registry = {
        "csv": csv_connector.ingest,
        "postgres": postgres_connector.ingest,
        "snowflake": snowflake_connector.ingest,
        "filesystem": filesystem_connector.ingest,
        "api": api_connector.ingest,
        "s3": s3_connector.ingest,
    }
    if connector_type not in registry:
        raise ConnectorError(f"Unknown connector type: {connector_type}")
    return registry[connector_type]


def ingest_datasource(datasource) -> Tuple[pd.DataFrame, dict]:
    """High-level entry: take a DataSource model instance, return (df, schema)."""
    fn = get_connector(datasource.connector_type)
    df, schema = fn(datasource.connection_config or {}, datasource.id)
    if df is None or len(df.columns) == 0:
        raise ConnectorError("Connector returned no columns.")
    return df, schema

# refactor update 6609

# refactor update 4329
