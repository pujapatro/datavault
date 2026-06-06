"""Incident management with SLA tracking and comment threads."""
from django.conf import settings
from django.db import models


class Incident(models.Model):
    class Severity(models.TextChoices):
        P1 = "p1", "P1 — Critical"
        P2 = "p2", "P2 — High"
        P3 = "p3", "P3 — Medium"
        P4 = "p4", "P4 — Low"

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        INVESTIGATING = "investigating", "Investigating"
        RESOLVED = "resolved", "Resolved"
        CLOSED = "closed", "Closed"

    datasource = models.ForeignKey(
        "catalog.DataSource", on_delete=models.CASCADE, related_name="incidents"
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    severity = models.CharField(max_length=4, choices=Severity.choices, default=Severity.P3)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.OPEN)
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="assigned_incidents",
    )
    sla_deadline = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    rule_result = models.ForeignKey(
        "rules.RuleResult", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="incidents",
    )
    drift_result = models.ForeignKey(
        "drift.DriftResult", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="incidents",
    )
    schema_change = models.ForeignKey(
        "schema_tracker.SchemaChangeEvent", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="incidents",
    )
    ai_explanation = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"[{self.severity.upper()}] {self.title}"

    @property
    def sla_breached(self) -> bool:
        from django.utils import timezone
        if not self.sla_deadline:
            return False
        end = self.resolved_at or timezone.now()
        return end > self.sla_deadline


class IncidentComment(models.Model):
    incident = models.ForeignKey(
        Incident, on_delete=models.CASCADE, related_name="comments"
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self) -> str:
        return f"Comment on #{self.incident_id}"
