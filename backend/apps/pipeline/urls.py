from django.urls import path

from apps.pipeline.views import (
    PipelineRunListView,
    RunPipelineView,
    SchedulerStatusView,
)

urlpatterns = [
    path("run/<int:datasource_id>/", RunPipelineView.as_view(), name="pipeline-run"),
    path("runs/<int:datasource_id>/", PipelineRunListView.as_view(), name="pipeline-runs"),
    path("scheduler-status/", SchedulerStatusView.as_view(), name="scheduler-status"),
]

# refactor update 1883
