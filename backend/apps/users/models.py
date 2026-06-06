"""User and audit-log models."""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Application user with a coarse RBAC role and a business domain."""

    class Role(models.TextChoices):
        ADMIN = "admin", "Admin"
        STEWARD = "steward", "Steward"
        VIEWER = "viewer", "Viewer"

    role = models.CharField(max_length=16, choices=Role.choices, default=Role.VIEWER)
    domain = models.TextField(blank=True, default="")

    def __str__(self) -> str:
        return f"{self.username} ({self.role})"


class AuditLog(models.Model):
    """Immutable record of mutating actions taken through the API."""

    user = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL, related_name="audit_logs"
    )
    action = models.CharField(max_length=16)  # e.g. POST / PATCH / DELETE
    resource_type = models.CharField(max_length=128, blank=True, default="")
    resource_id = models.CharField(max_length=128, blank=True, default="")
    before_state = models.JSONField(null=True, blank=True)
    after_state = models.JSONField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self) -> str:
        return f"{self.action} {self.resource_type}:{self.resource_id} @ {self.timestamp:%Y-%m-%d %H:%M}"
