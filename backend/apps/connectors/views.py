from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from apps.connectors.models import ConnectorRun
from apps.connectors.serializers import ConnectorRunSerializer


class ConnectorRunListView(generics.ListAPIView):
    serializer_class = ConnectorRunSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ConnectorRun.objects.filter(datasource_id=self.kwargs["datasource_id"])
