from rest_framework import serializers

from apps.catalog.models import DataCatalogEntry, DataSource
from apps.incidents.models import Incident
from apps.profiling.models import ProfilingRun


class DataSourceSerializer(serializers.ModelSerializer):
    owner_username = serializers.CharField(source="owner.username", default=None, read_only=True)
    latest_dq_score = serializers.SerializerMethodField()
    open_incidents = serializers.SerializerMethodField()
    last_run_at = serializers.SerializerMethodField()

    class Meta:
        model = DataSource
        fields = [
            "id", "name", "description", "connector_type", "connection_config",
            "owner", "owner_username", "sensitivity", "tags", "is_active",
            "created_at", "updated_at", "latest_dq_score", "open_incidents",
            "last_run_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def _latest_run(self, obj):
        if not hasattr(obj, "_cached_run"):
            obj._cached_run = (
                ProfilingRun.objects.filter(datasource=obj, status="success")
                .order_by("-run_at")
                .first()
            )
        return obj._cached_run

    def get_latest_dq_score(self, obj):
        run = self._latest_run(obj)
        return round(run.overall_dq_score, 1) if run else None

    def get_last_run_at(self, obj):
        run = self._latest_run(obj)
        return run.run_at if run else None

    def get_open_incidents(self, obj):
        return Incident.objects.filter(
            datasource=obj, status__in=["open", "investigating"]
        ).count()


class DataCatalogEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = DataCatalogEntry
        fields = [
            "id", "datasource", "column_name", "business_description",
            "declared_type", "is_pii", "is_nullable", "notes", "updated_by",
            "updated_at",
        ]
        read_only_fields = ["id", "updated_at", "datasource", "updated_by"]
