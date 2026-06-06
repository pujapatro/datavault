from rest_framework import serializers

from apps.schema_tracker.models import SchemaChangeEvent, SchemaSnapshot


class SchemaSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = SchemaSnapshot
        fields = ["id", "datasource", "profiling_run", "schema_json", "captured_at"]


class SchemaChangeEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = SchemaChangeEvent
        fields = "__all__"
