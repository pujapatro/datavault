"""CSV / Parquet connector. Reads a local file path into a pandas DataFrame."""
from __future__ import annotations

import os
from typing import Tuple

import pandas as pd

from .base import ConnectorError, schema_from_dataframe


def ingest(config: dict, datasource_id: int) -> Tuple[pd.DataFrame, dict]:
    path = config.get("path") or config.get("file_path")
    if not path:
        raise ConnectorError("CSV connector requires a 'path' in connection_config.")

    # Resolve relative paths against the project root (datavault/).
    if not os.path.isabs(path):
        from django.conf import settings
        candidate = settings.BASE_DIR.parent / path
        path = str(candidate) if candidate.exists() else path

    if not os.path.exists(path):
        raise ConnectorError(f"File not found: {path}")

    try:
        if path.lower().endswith(".parquet"):
            df = pd.read_parquet(path)
        else:
            df = pd.read_csv(path)
    except Exception as exc:  # noqa: BLE001
        raise ConnectorError(f"Failed to read file: {exc}") from exc

    return df, schema_from_dataframe(df)
