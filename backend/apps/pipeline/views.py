from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.catalog.models import DataSource
from apps.pipeline.models import PipelineRun
from apps.pipeline.runner import run_pipeline
from apps.pipeline.scheduler import get_status
from apps.pipeline.serializers import PipelineRunSerializer
from apps.users.permissions import IsStewardOrAdmin


class RunPipelineView(APIView):
    permission_classes = [IsStewardOrAdmin]

    def post(self, request, datasource_id):
        if not DataSource.objects.filter(id=datasource_id).exists():
            return Response({"detail": "Datasource not found"}, status=404)
        try:
            summary = run_pipeline(datasource_id, triggered_by="manual")
        except Exception as exc:  # noqa: BLE001
            return Response({"detail": str(exc)}, status=500)
        http_status = status.HTTP_200_OK if "error" not in summary else status.HTTP_400_BAD_REQUEST
        return Response(summary, status=http_status)


class PipelineRunListView(generics.ListAPIView):
    serializer_class = PipelineRunSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return PipelineRun.objects.filter(datasource_id=self.kwargs["datasource_id"])


class SchedulerStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(get_status())
