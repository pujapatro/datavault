from django.urls import path

from apps.users.views import AuditLogListView

urlpatterns = [
    path("logs/", AuditLogListView.as_view(), name="audit-logs"),
]
