"""Schema diffing: compares the current schema to the last snapshot."""
from __future__ import annotations

from datetime import timedelta

from django.utils import timezone

from apps.incidents.models import Incident
from apps.schema_tracker.models import SchemaChangeEvent, SchemaSnapshot


def check_schema(datasource_id: int, schema: dict, profiling_run=None) -> dict:
    """Compare ``schema`` (col -> dtype) against the last snapshot, log changes."""
    schema = {str(k): str(v) for k, v in schema.items()}
    previous = (
        SchemaSnapshot.objects.filter(datasource_id=datasource_id)
        .order_by("-captured_at")
        .first()
    )

    summary = {"added": 0, "dropped": 0, "type_changed": 0, "breaking": 0,
               "incidents_created": 0}

    if previous is not None:
        prev = {str(k): str(v) for k, v in (previous.schema_json or {}).items()}
        added = set(schema) - set(prev)
        dropped = set(prev) - set(schema)
        common = set(schema) & set(prev)

        for col in sorted(added):
            _event(datasource_id, "column_added", col, None,
                   {"type": schema[col]}, is_breaking=False)
            summary["added"] += 1
        for col in sorted(dropped):
            _event(datasource_id, "column_dropped", col, {"type": prev[col]},
                   None, is_breaking=True)
            summary["dropped"] += 1
            summary["breaking"] += 1
            summary["incidents_created"] += _breaking_incident(datasource_id, col,
                                                               "dropped")
        for col in sorted(common):
            if prev[col] != schema[col]:
                _event(datasource_id, "type_changed", col, {"type": prev[col]},
                       {"type": schema[col]}, is_breaking=True)
                summary["type_changed"] += 1
                summary["breaking"] += 1
                summary["incidents_created"] += _breaking_incident(
                    datasource_id, col, f"type changed {prev[col]} -> {schema[col]}"
                )

    SchemaSnapshot.objects.create(
        datasource_id=datasource_id, profiling_run=profiling_run, schema_json=schema
    )
    return summary


def _event(datasource_id, change_type, column, before, after, is_breaking):
    SchemaChangeEvent.objects.create(
        datasource_id=datasource_id,
        change_type=change_type,
        column_name=column,
        before_state=before,
        after_state=after,
        is_breaking=is_breaking,
    )


def _breaking_incident(datasource_id, column, detail) -> int:
    change = SchemaChangeEvent.objects.filter(
        datasource_id=datasource_id, column_name=column
    ).order_by("-detected_at").first()
    Incident.objects.create(
        datasource_id=datasource_id,
        title=f"Breaking schema change: {column}",
        description=f"Column '{column}' {detail}. Downstream consumers may break.",
        severity=Incident.Severity.P1,
        status=Incident.Status.OPEN,
        sla_deadline=timezone.now() + timedelta(hours=4),
        schema_change=change,
    )
    return 1
