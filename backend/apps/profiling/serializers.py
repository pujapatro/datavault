from rest_framework import serializers

from apps.profiling.models import ColumnProfile, ProfilingRun


class ColumnProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = ColumnProfile
        fields = "__all__"


class ProfilingRunSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProfilingRun
        fields = ["id", "datasource", "connector_run", "run_at", "row_count",
                  "column_count", "overall_dq_score", "status"]
