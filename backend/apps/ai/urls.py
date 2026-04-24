from django.urls import path

from apps.ai.views import ExplainIncidentView, WeeklyReportTextView

urlpatterns = [
    path("explain/", ExplainIncidentView.as_view(), name="ai-explain"),
    path("report/", WeeklyReportTextView.as_view(), name="ai-report"),
]

# refactor update 2317

# refactor update 1056

# refactor update 6795
