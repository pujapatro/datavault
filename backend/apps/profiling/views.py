from django.db.models import Avg
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.profiling.models import ColumnProfile, ProfilingRun
from apps.profiling.serializers import ColumnProfileSerializer, ProfilingRunSerializer


class ProfilingRunListView(generics.ListAPIView):
    serializer_class = ProfilingRunSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ProfilingRun.objects.filter(datasource_id=self.kwargs["datasource_id"])


class RunColumnsView(generics.ListAPIView):
    serializer_class = ColumnProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ColumnProfile.objects.filter(profiling_run_id=self.kwargs["run_id"])


class RunSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, run_id):
        run = ProfilingRun.objects.filter(id=run_id).first()
        if not run:
            return Response({"detail": "Not found"}, status=404)
        cols = ColumnProfile.objects.filter(profiling_run=run)
        return Response({
            "run_id": run.id,
            "row_count": run.row_count,
            "column_count": run.column_count,
            "overall_dq_score": run.overall_dq_score,
            "avg_null_rate": cols.aggregate(v=Avg("null_rate"))["v"] or 0.0,
            "run_at": run.run_at,
        })
