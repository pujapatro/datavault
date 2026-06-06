"""REST API connector. Polls a URL and flattens the JSON response to a DataFrame."""
from __future__ import annotations

from typing import Tuple

import pandas as pd
import requests

from .base import ConnectorError, schema_from_dataframe


def _dig(payload, path: str):
    """Navigate a dotted path like 'data.results' into nested JSON."""
    if not path:
        return payload
    node = payload
    for key in path.split("."):
        if isinstance(node, dict) and key in node:
            node = node[key]
        else:
            raise ConnectorError(f"response_data_path '{path}' not found in response.")
    return node


def ingest(config: dict, datasource_id: int) -> Tuple[pd.DataFrame, dict]:
    url = config.get("url")
    if not url:
        raise ConnectorError("API connector requires a 'url'.")

    method = (config.get("method") or "GET").upper()
    headers = dict(config.get("headers") or {})
    token = config.get("auth_token")
    if token:
        headers.setdefault("Authorization", f"Bearer {token}")

    try:
        resp = requests.request(
            method, url, headers=headers, json=config.get("body"), timeout=30
        )
        resp.raise_for_status()
        payload = resp.json()
    except Exception as exc:  # noqa: BLE001
        raise ConnectorError(f"API request failed: {exc}") from exc

    records = _dig(payload, config.get("response_data_path", ""))
    if isinstance(records, dict):
        records = [records]
    try:
        df = pd.json_normalize(records)
    except Exception as exc:  # noqa: BLE001
        raise ConnectorError(f"Could not flatten API response: {exc}") from exc

    if df.empty:
        raise ConnectorError("API returned an empty dataset.")
    return df, schema_from_dataframe(df)
