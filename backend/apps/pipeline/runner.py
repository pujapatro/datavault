"""Pipeline orchestrator.

run_pipeline(datasource_id, triggered_by) drives the full flow:
    connector -> profiler -> rules -> drift -> schema -> forecasts
recording a PipelineRun + ConnectorRun and returning a summary dict.
"""
from __future__ import annotations

import logging

from django.utils import timezone

logger = logging.getLogger(__name__)


def run_pipeline(datasource_id: int, triggered_by: str = "manual") -> dict:
    from apps.catalog.models import DataSource
    from apps.connectors.base import ConnectorError, ingest_datasource
    from apps.connectors.models import ConnectorRun
    from apps.drift import detector
    from apps.pipeline.models import PipelineRun
    from apps.profiling import profiler
    from apps.rules import engine
    from apps.schema_tracker import tracker

    datasource = DataSource.objects.get(id=datasource_id)
    pipeline_run = PipelineRun.objects.create(
        datasource=datasource, triggered_by=triggered_by,
        status=PipelineRun.Status.RUNNING,
    )
    connector_run = ConnectorRun.objects.create(
        datasource=datasource, status=ConnectorRun.Status.RUNNING
    )

    summary = {
        "rows_ingested": 0, "columns_profiled": 0, "rules_passed": 0,
        "rules_failed": 0, "drift_alerts": 0, "schema_changes": 0,
        "incidents_created": 0, "forecasts_created": 0,
    }

    try:
        # 1-3. Ingest.
        df, schema = ingest_datasource(datasource)
        connector_run.status = ConnectorRun.Status.SUCCESS
        connector_run.rows_ingested = int(len(df))
        connector_run.completed_at = timezone.now()
        connector_run.source_details = {"columns": list(df.columns)[:50]}
        connector_run.save()
        summary["rows_ingested"] = int(len(df))

        # 4. Profile.
        prof_run = profiler.profile(df, datasource_id, connector_run=connector_run)
        summary["columns_profiled"] = prof_run.column_count

        # 5. Rules.
        rule_summary = engine.run_rules(datasource_id, prof_run, df)
        summary["rules_passed"] = rule_summary["passed"]
        summary["rules_failed"] = rule_summary["failed"]
        summary["incidents_created"] += rule_summary["incidents_created"]

        # 6. Drift.
        drift_summary = detector.detect_drift(datasource_id, prof_run)
        summary["drift_alerts"] = drift_summary["alerts"]
        summary["incidents_created"] += drift_summary["incidents_created"]

        # 7. Schema.
        schema_summary = tracker.check_schema(datasource_id, schema, prof_run)
        summary["schema_changes"] = (
            schema_summary["added"] + schema_summary["dropped"]
            + schema_summary["type_changed"]
        )
        summary["incidents_created"] += schema_summary["incidents_created"]

        # 8. Forecasts.
        fc_summary = detector.run_forecasts(datasource_id)
        summary["forecasts_created"] = fc_summary["forecasts_created"]

        pipeline_run.status = PipelineRun.Status.COMPLETED
    except ConnectorError as exc:
        connector_run.status = ConnectorRun.Status.FAILED
        connector_run.error_message = str(exc)
        connector_run.completed_at = timezone.now()
        connector_run.save()
        pipeline_run.status = PipelineRun.Status.FAILED
        summary["error"] = str(exc)
        logger.warning("Pipeline failed for datasource %s: %s", datasource_id, exc)
    except Exception as exc:  # noqa: BLE001
        connector_run.status = ConnectorRun.Status.FAILED
        connector_run.error_message = str(exc)
        connector_run.completed_at = timezone.now()
        connector_run.save()
        pipeline_run.status = PipelineRun.Status.FAILED
        summary["error"] = str(exc)
        logger.exception("Unexpected pipeline error for datasource %s", datasource_id)

    pipeline_run.completed_at = timezone.now()
    pipeline_run.summary = summary
    pipeline_run.save()
    return summary

# refactor update 7842
