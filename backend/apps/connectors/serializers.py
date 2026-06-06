from rest_framework import serializers

from apps.connectors.models import ConnectorRun


class ConnectorRunSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConnectorRun
        fields = ["id", "datasource", "status", "started_at", "completed_at",
                  "rows_ingested", "error_message", "source_details"]
