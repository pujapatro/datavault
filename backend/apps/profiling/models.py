"""Profiling runs and per-column statistical profiles."""
from django.db import models


class ProfilingRun(models.Model):
    class Status(models.TextChoices):
        RUNNING = "running", "Running"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"

    datasource = models.ForeignKey(
        "catalog.DataSource", on_delete=models.CASCADE, related_name="profiling_runs"
    )
    connector_run = models.ForeignKey(
        "connectors.ConnectorRun",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="profiling_runs",
    )
    run_at = models.DateTimeField(auto_now_add=True)
    row_count = models.IntegerField(default=0)
    column_count = models.IntegerField(default=0)
    overall_dq_score = models.FloatField(default=0.0)  # 0-100
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.RUNNING)

    class Meta:
        ordering = ["-run_at"]

    def __str__(self) -> str:
        return f"ProfilingRun#{self.pk} {self.datasource_id} dq={self.overall_dq_score:.1f}"


class ColumnProfile(models.Model):
    profiling_run = models.ForeignKey(
        ProfilingRun, on_delete=models.CASCADE, related_name="column_profiles"
    )
    column_name = models.CharField(max_length=255)
    null_count = models.IntegerField(default=0)
    null_rate = models.FloatField(default=0.0)
    distinct_count = models.IntegerField(default=0)
    cardinality_ratio = models.FloatField(default=0.0)
    min_val = models.CharField(max_length=255, null=True, blank=True)
    max_val = models.CharField(max_length=255, null=True, blank=True)
    mean = models.FloatField(null=True, blank=True)
    median = models.FloatField(null=True, blank=True)
    std_dev = models.FloatField(null=True, blank=True)
    skewness = models.FloatField(null=True, blank=True)
    p5 = models.FloatField(null=True, blank=True)
    p25 = models.FloatField(null=True, blank=True)
    p75 = models.FloatField(null=True, blank=True)
    p95 = models.FloatField(null=True, blank=True)
    detected_type = models.CharField(max_length=64, blank=True, default="")
    type_mismatch_rate = models.FloatField(default=0.0)
    pattern_match_rate = models.FloatField(default=0.0)

    class Meta:
        ordering = ["column_name"]

    def __str__(self) -> str:
        return f"{self.column_name} (run {self.profiling_run_id})"
