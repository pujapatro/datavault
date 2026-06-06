"""Root URL configuration for DataVault."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("apps.users.urls")),
    path("api/catalog/", include("apps.catalog.urls")),
    path("api/connectors/", include("apps.connectors.urls")),
    path("api/profiling/", include("apps.profiling.urls")),
    path("api/rules/", include("apps.rules.urls")),
    path("api/drift/", include("apps.drift.urls")),
    path("api/schema/", include("apps.schema_tracker.urls")),
    path("api/incidents/", include("apps.incidents.urls")),
    path("api/lineage/", include("apps.lineage.urls")),
    path("api/pipeline/", include("apps.pipeline.urls")),
    path("api/ai/", include("apps.ai.urls")),
    path("api/reports/", include("apps.reports.urls")),
    path("api/audit/", include("apps.users.audit_urls")),
]
