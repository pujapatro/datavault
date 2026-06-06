"""Schema snapshots and detected schema-change events."""
from django.db import models


class SchemaSnapshot(models.Model):
    datasource = models.ForeignKey(
        "catalog.DataSource", on_delete=models.CASCADE, related_name="schema_snapshots"
    )
    profiling_run = models.ForeignKey(
        "profiling.ProfilingRun",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="schema_snapshots",
    )
    schema_json = models.JSONField(default=dict)
    captured_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-captured_at"]

    def __str__(self) -> str:
        return f"Snapshot {self.datasource_id} @ {self.captured_at:%Y-%m-%d %H:%M}"


class SchemaChangeEvent(models.Model):
    class ChangeType(models.TextChoices):
        COLUMN_ADDED = "column_added", "Column Added"
        COLUMN_DROPPED = "column_dropped", "Column Dropped"
        TYPE_CHANGED = "type_changed", "Type Changed"
        COLUMN_RENAMED = "column_renamed", "Column Renamed"

    datasource = models.ForeignKey(
        "catalog.DataSource", on_delete=models.CASCADE, related_name="schema_changes"
    )
    change_type = models.CharField(max_length=24, choices=ChangeType.choices)
    column_name = models.CharField(max_length=255)
    before_state = models.JSONField(null=True, blank=True)
    after_state = models.JSONField(null=True, blank=True)
    is_breaking = models.BooleanField(default=False)
    detected_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-detected_at"]

    def __str__(self) -> str:
        return f"{self.change_type} {self.column_name}"
