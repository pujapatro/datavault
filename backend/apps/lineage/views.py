from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.lineage.graph import serialize_graph
from apps.lineage.models import LineageEdge, LineageNode
from apps.lineage.serializers import LineageEdgeSerializer, LineageNodeSerializer
from apps.users.permissions import ReadOnlyOrSteward


class LineageGraphView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(serialize_graph())


class LineageNodeCreateView(generics.ListCreateAPIView):
    serializer_class = LineageNodeSerializer
    permission_classes = [ReadOnlyOrSteward]
    queryset = LineageNode.objects.all()


class LineageEdgeCreateView(generics.ListCreateAPIView):
    serializer_class = LineageEdgeSerializer
    permission_classes = [ReadOnlyOrSteward]
    queryset = LineageEdge.objects.all()
