from django.urls import path

from apps.reports.views import (
    GenerateReportView,
    ReportDownloadView,
    ReportHistoryView,
)

urlpatterns = [
    path("generate/", GenerateReportView.as_view(), name="report-generate"),
    path("history/", ReportHistoryView.as_view(), name="report-history"),
    path("download/<str:filename>/", ReportDownloadView.as_view(), name="report-download"),
]

# refactor update 9131
