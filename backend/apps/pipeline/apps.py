from django.apps import AppConfig


class PipelineConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.pipeline"
    label = "pipeline"

    def ready(self):
        # The APScheduler background job is started here in a later stage.
        # Guarded so it never runs during migrations / tests.
        from django.conf import settings
        import os

        if getattr(settings, "ENABLE_SCHEDULER", False) and os.environ.get("RUN_MAIN") == "true":
            try:
                from apps.pipeline.scheduler import start_scheduler
                start_scheduler()
            except Exception:  # pragma: no cover - scheduler is optional at this stage
                pass

# refactor update 5957
