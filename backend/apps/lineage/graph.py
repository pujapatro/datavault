"""Lineage graph builder.

Builds a NetworkX DiGraph from LineageNode/LineageEdge rows, annotates source
nodes with their latest DQ score and open-incident count, and serialises to a
{nodes, edges} JSON payload for the D3.js force-directed graph on the frontend.
"""
from __future__ import annotations

import networkx as nx

from apps.incidents.models import Incident
from apps.lineage.models import LineageEdge, LineageNode
from apps.profiling.models import ProfilingRun


def build_graph() -> nx.DiGraph:
    g = nx.DiGraph()
    for node in LineageNode.objects.select_related("datasource").all():
        g.add_node(
            node.id,
            label=node.label,
            node_type=node.node_type,
            datasource_id=node.datasource_id,
            metadata=node.metadata or {},
        )
    for edge in LineageEdge.objects.all():
        g.add_edge(
            edge.source_node_id,
            edge.target_node_id,
            description=edge.transformation_description,
        )
    return g


def _annotations(datasource_id):
    if not datasource_id:
        return {"dq_score": None, "open_incidents": 0}
    last_run = (
        ProfilingRun.objects.filter(datasource_id=datasource_id, status="success")
        .order_by("-run_at")
        .first()
    )
    open_incidents = Incident.objects.filter(
        datasource_id=datasource_id, status__in=["open", "investigating"]
    ).count()
    return {
        "dq_score": round(last_run.overall_dq_score, 1) if last_run else None,
        "open_incidents": open_incidents,
    }


def serialize_graph() -> dict:
    """Return {nodes: [...], edges: [...]} ready for D3."""
    g = build_graph()
    nodes = []
    for node_id, data in g.nodes(data=True):
        ann = _annotations(data.get("datasource_id"))
        nodes.append(
            {
                "id": node_id,
                "label": data.get("label", ""),
                "node_type": data.get("node_type", "transform"),
                "datasource_id": data.get("datasource_id"),
                "dq_score": ann["dq_score"],
                "open_incidents": ann["open_incidents"],
                "metadata": data.get("metadata", {}),
            }
        )
    edges = [
        {
            "source": s,
            "target": t,
            "description": d.get("description", ""),
        }
        for s, t, d in g.edges(data=True)
    ]
    return {"nodes": nodes, "edges": edges}
