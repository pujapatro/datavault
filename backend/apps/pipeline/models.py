"""Pipeline orchestration run records."""
from django.db import models


class PipelineRun(models.Model):
    class TriggeredBy(models.TextChoices):
        MANUAL = "manual", "Manual"
        SCHEDULER = "scheduler", "Scheduler"

    class Status(models.TextChoices):
        RUNNING = "running", "Running"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    datasource = models.ForeignKey(
        "catalog.DataSource", on_delete=models.CASCADE, related_name="pipeline_runs"
    )
    triggered_by = models.CharField(
        max_length=16, choices=TriggeredBy.choices, default=TriggeredBy.MANUAL
    )
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.RUNNING)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    summary = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self) -> str:
        return f"PipelineRun#{self.pk} {self.datasource_id} [{self.status}]"

# refactor update 4958
