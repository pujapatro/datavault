from rest_framework import serializers

from apps.pipeline.models import PipelineRun


class PipelineRunSerializer(serializers.ModelSerializer):
    datasource_name = serializers.CharField(source="datasource.name", read_only=True)

    class Meta:
        model = PipelineRun
        fields = ["id", "datasource", "datasource_name", "triggered_by", "status",
                  "started_at", "completed_at", "summary"]
