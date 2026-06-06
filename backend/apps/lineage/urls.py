from django.urls import path

from apps.lineage.views import (
    LineageEdgeCreateView,
    LineageGraphView,
    LineageNodeCreateView,
)

urlpatterns = [
    path("graph/", LineageGraphView.as_view(), name="lineage-graph"),
    path("nodes/", LineageNodeCreateView.as_view(), name="lineage-nodes"),
    path("edges/", LineageEdgeCreateView.as_view(), name="lineage-edges"),
]
