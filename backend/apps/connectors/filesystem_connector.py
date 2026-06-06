"""Local filesystem connector using watchdog.

- snapshot(): combine all CSV/Parquet files in a folder into one DataFrame.
- start_watching(): launch a watchdog Observer that triggers a pipeline run
  whenever a new file lands in the folder.
"""
from __future__ import annotations

import glob
import os
from typing import Tuple

import pandas as pd

from .base import ConnectorError, schema_from_dataframe

_OBSERVERS: dict = {}


def _resolve_folder(config: dict) -> str:
    folder = config.get("folder") or config.get("path")
    if not folder:
        raise ConnectorError("Filesystem connector requires a 'folder' path.")
    if not os.path.isabs(folder):
        from django.conf import settings
        candidate = settings.BASE_DIR.parent / folder
        if candidate.exists():
            folder = str(candidate)
    if not os.path.isdir(folder):
        raise ConnectorError(f"Folder not found: {folder}")
    return folder


def ingest(config: dict, datasource_id: int) -> Tuple[pd.DataFrame, dict]:
    folder = _resolve_folder(config)
    files = sorted(
        glob.glob(os.path.join(folder, "*.csv"))
        + glob.glob(os.path.join(folder, "*.parquet"))
    )
    if not files:
        raise ConnectorError(f"No CSV/Parquet files found in {folder}.")

    frames = []
    for fp in files:
        try:
            frames.append(
                pd.read_parquet(fp) if fp.endswith(".parquet") else pd.read_csv(fp)
            )
        except Exception as exc:  # noqa: BLE001
            raise ConnectorError(f"Failed to read {fp}: {exc}") from exc

    df = pd.concat(frames, ignore_index=True) if len(frames) > 1 else frames[0]
    return df, schema_from_dataframe(df)


def start_watching(config: dict, datasource_id: int) -> bool:
    """Start a watchdog observer that runs the pipeline on new files."""
    try:
        from watchdog.events import FileSystemEventHandler
        from watchdog.observers import Observer
    except ImportError:
        return False

    folder = _resolve_folder(config)
    if datasource_id in _OBSERVERS:
        return True

    class _Handler(FileSystemEventHandler):
        def on_created(self, event):
            if event.is_directory:
                return
            if event.src_path.lower().endswith((".csv", ".parquet")):
                try:
                    from apps.pipeline.runner import run_pipeline
                    run_pipeline(datasource_id, triggered_by="scheduler")
                except Exception:  # noqa: BLE001
                    pass

    observer = Observer()
    observer.schedule(_Handler(), folder, recursive=False)
    observer.daemon = True
    observer.start()
    _OBSERVERS[datasource_id] = observer
    return True
