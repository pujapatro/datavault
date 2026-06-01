from django.urls import path

from apps.profiling.views import ProfilingRunListView, RunColumnsView, RunSummaryView

urlpatterns = [
    path("runs/<int:datasource_id>/", ProfilingRunListView.as_view(), name="profiling-runs"),
    path("runs/<int:run_id>/columns/", RunColumnsView.as_view(), name="run-columns"),
    path("runs/<int:run_id>/summary/", RunSummaryView.as_view(), name="run-summary"),
]

# refactor update 6797

# refactor update 3572
