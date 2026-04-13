"""Data catalog: registered data sources and per-column business metadata."""
from django.conf import settings
from django.db import models


class DataSource(models.Model):
    class ConnectorType(models.TextChoices):
        CSV = "csv", "CSV / Parquet"
        POSTGRES = "postgres", "PostgreSQL"
        SNOWFLAKE = "snowflake", "Snowflake"
        FILESYSTEM = "filesystem", "Local Folder"
        API = "api", "REST API"

    class Sensitivity(models.TextChoices):
        PUBLIC = "public", "Public"
        INTERNAL = "internal", "Internal"
        CONFIDENTIAL = "confidential", "Confidential"
        PII = "pii", "PII"

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    connector_type = models.CharField(max_length=16, choices=ConnectorType.choices)
    connection_config = models.JSONField(default=dict, blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="owned_datasources",
    )
    sensitivity = models.CharField(
        max_length=16, choices=Sensitivity.choices, default=Sensitivity.INTERNAL
    )
    tags = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.name} [{self.connector_type}]"


class DataCatalogEntry(models.Model):
    datasource = models.ForeignKey(
        DataSource, on_delete=models.CASCADE, related_name="catalog_entries"
    )
    column_name = models.CharField(max_length=255)
    business_description = models.TextField(blank=True, default="")
    declared_type = models.CharField(max_length=64, blank=True, default="")
    is_pii = models.BooleanField(default=False)
    is_nullable = models.BooleanField(default=True)
    notes = models.TextField(blank=True, default="")
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("datasource", "column_name")
        ordering = ["column_name"]

    def __str__(self) -> str:
        return f"{self.datasource.name}.{self.column_name}"

# refactor update 2061

# refactor update 7121
