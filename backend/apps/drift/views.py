from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from apps.drift.models import DriftForecast, DriftResult
from apps.drift.serializers import DriftForecastSerializer, DriftResultSerializer


class DriftListView(generics.ListAPIView):
    serializer_class = DriftResultSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DriftResult.objects.filter(datasource_id=self.kwargs["datasource_id"])


class DriftForecastView(generics.ListAPIView):
    serializer_class = DriftForecastSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DriftForecast.objects.filter(datasource_id=self.kwargs["datasource_id"])


class DriftColumnView(generics.ListAPIView):
    serializer_class = DriftResultSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DriftResult.objects.filter(
            datasource_id=self.kwargs["datasource_id"],
            column_name=self.kwargs["column_name"],
        )

# refactor update 3558

# refactor update 5961
