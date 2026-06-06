from rest_framework import serializers

from apps.incidents.models import Incident, IncidentComment


class IncidentCommentSerializer(serializers.ModelSerializer):
    author_username = serializers.CharField(source="author.username", default=None, read_only=True)

    class Meta:
        model = IncidentComment
        fields = ["id", "incident", "author", "author_username", "content", "created_at"]
        read_only_fields = ["id", "created_at", "author", "incident"]


class IncidentSerializer(serializers.ModelSerializer):
    datasource_name = serializers.CharField(source="datasource.name", read_only=True)
    assigned_username = serializers.CharField(source="assigned_to.username", default=None, read_only=True)
    sla_breached = serializers.BooleanField(read_only=True)
    comment_count = serializers.SerializerMethodField()

    class Meta:
        model = Incident
        fields = [
            "id", "datasource", "datasource_name", "title", "description",
            "severity", "status", "assigned_to", "assigned_username",
            "sla_deadline", "created_at", "resolved_at", "rule_result",
            "drift_result", "schema_change", "ai_explanation", "sla_breached",
            "comment_count",
        ]
        read_only_fields = ["id", "created_at"]

    def get_comment_count(self, obj):
        return obj.comments.count()
