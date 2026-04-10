"""Statistical drift detection results and predictive forecasts."""
from django.db import models


class DriftResult(models.Model):
    class DriftStatus(models.TextChoices):
        NONE = "none", "None"
        WARNING = "warning", "Warning"
        SIGNIFICANT = "significant", "Significant"
        CRITICAL = "critical", "Critical"

    datasource = models.ForeignKey(
        "catalog.DataSource", on_delete=models.CASCADE, related_name="drift_results"
    )
    column_name = models.CharField(max_length=255)
    run_at = models.DateTimeField(auto_now_add=True)
    ks_statistic = models.FloatField(null=True, blank=True)
    ks_pvalue = models.FloatField(null=True, blank=True)
    psi_score = models.FloatField(null=True, blank=True)
    chi_square_statistic = models.FloatField(null=True, blank=True)
    drift_status = models.CharField(
        max_length=16, choices=DriftStatus.choices, default=DriftStatus.NONE
    )
    baseline_run = models.ForeignKey(
        "profiling.ProfilingRun",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="drift_as_baseline",
    )
    current_run = models.ForeignKey(
        "profiling.ProfilingRun",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="drift_as_current",
    )

    class Meta:
        ordering = ["-run_at"]

    def __str__(self) -> str:
        return f"Drift {self.column_name} [{self.drift_status}]"


class DriftForecast(models.Model):
    datasource = models.ForeignKey(
        "catalog.DataSource", on_delete=models.CASCADE, related_name="drift_forecasts"
    )
    column_name = models.CharField(max_length=255)
    metric_name = models.CharField(max_length=64, default="null_rate")
    forecast_date = models.DateField()
    predicted_value = models.FloatField()
    lower_bound = models.FloatField()
    upper_bound = models.FloatField()
    will_breach_threshold = models.BooleanField(default=False)
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["forecast_date"]

    def __str__(self) -> str:
        return f"Forecast {self.column_name}.{self.metric_name} @ {self.forecast_date}"

# refactor update 4668
