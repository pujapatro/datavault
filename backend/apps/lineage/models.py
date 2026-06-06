"""Data lineage graph nodes and edges."""
from django.db import models


class LineageNode(models.Model):
    class NodeType(models.TextChoices):
        SOURCE = "source", "Source"
        TRANSFORM = "transform", "Transform"
        OUTPUT = "output", "Output"

    datasource = models.ForeignKey(
        "catalog.DataSource", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="lineage_nodes",
    )
    node_type = models.CharField(max_length=16, choices=NodeType.choices)
    label = models.CharField(max_length=255)
    metadata = models.JSONField(default=dict, blank=True)

    def __str__(self) -> str:
        return f"{self.label} [{self.node_type}]"


class LineageEdge(models.Model):
    source_node = models.ForeignKey(
        LineageNode, on_delete=models.CASCADE, related_name="outgoing_edges"
    )
    target_node = models.ForeignKey(
        LineageNode, on_delete=models.CASCADE, related_name="incoming_edges"
    )
    transformation_description = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("source_node", "target_node")

    def __str__(self) -> str:
        return f"{self.source_node_id} -> {self.target_node_id}"
