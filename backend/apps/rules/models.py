"""Data-quality rule definitions and evaluation results."""
from django.conf import settings
from django.db import models


class DQRule(models.Model):
    class RuleType(models.TextChoices):
        NULL_RATE = "null_rate", "Null Rate"
        OUTLIER_RATE = "outlier_rate", "Outlier Rate"
        UNIQUENESS = "uniqueness", "Uniqueness"
        REFERENTIAL = "referential", "Referential"
        RANGE = "range", "Range"
        FRESHNESS = "freshness", "Freshness"
        CUSTOM_SQL = "custom_sql", "Custom SQL"

    class Severity(models.TextChoices):
        CRITICAL = "critical", "Critical"
        HIGH = "high", "High"
        MEDIUM = "medium", "Medium"
        LOW = "low", "Low"

    datasource = models.ForeignKey(
        "catalog.DataSource", on_delete=models.CASCADE, related_name="rules"
    )
    name = models.CharField(max_length=255)
    rule_type = models.CharField(max_length=24, choices=RuleType.choices)
    column_name = models.CharField(max_length=255, null=True, blank=True)
    severity = models.CharField(max_length=16, choices=Severity.choices, default=Severity.MEDIUM)
    threshold = models.FloatField(null=True, blank=True)
    sql_assertion = models.TextField(null=True, blank=True)
    is_enabled = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.name} ({self.rule_type})"


class RuleResult(models.Model):
    rule = models.ForeignKey(DQRule, on_delete=models.CASCADE, related_name="results")
    profiling_run = models.ForeignKey(
        "profiling.ProfilingRun", on_delete=models.CASCADE, related_name="rule_results"
    )
    passed = models.BooleanField(default=True)
    actual_value = models.FloatField(null=True, blank=True)
    threshold_value = models.FloatField(null=True, blank=True)
    evaluated_at = models.DateTimeField(auto_now_add=True)
    failure_message = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-evaluated_at"]

    def __str__(self) -> str:
        return f"RuleResult#{self.pk} {'PASS' if self.passed else 'FAIL'}"
