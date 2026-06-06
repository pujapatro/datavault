"""Connector ingestion run records."""
from django.db import models


class ConnectorRun(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        RUNNING = "running", "Running"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"

    datasource = models.ForeignKey(
        "catalog.DataSource", on_delete=models.CASCADE, related_name="connector_runs"
    )
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    rows_ingested = models.IntegerField(default=0)
    error_message = models.TextField(blank=True, default="")
    source_details = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self) -> str:
        return f"ConnectorRun#{self.pk} {self.datasource_id} [{self.status}]"
