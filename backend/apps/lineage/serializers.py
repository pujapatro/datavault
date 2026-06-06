from rest_framework import serializers

from apps.lineage.models import LineageEdge, LineageNode


class LineageNodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = LineageNode
        fields = ["id", "datasource", "node_type", "label", "metadata"]


class LineageEdgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = LineageEdge
        fields = ["id", "source_node", "target_node", "transformation_description", "created_at"]
        read_only_fields = ["id", "created_at"]
