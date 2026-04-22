from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from apps.schema_tracker.models import SchemaChangeEvent, SchemaSnapshot
from apps.schema_tracker.serializers import (
    SchemaChangeEventSerializer,
    SchemaSnapshotSerializer,
)


class SnapshotListView(generics.ListAPIView):
    serializer_class = SchemaSnapshotSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return SchemaSnapshot.objects.filter(datasource_id=self.kwargs["datasource_id"])


class ChangeListView(generics.ListAPIView):
    serializer_class = SchemaChangeEventSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return SchemaChangeEvent.objects.filter(datasource_id=self.kwargs["datasource_id"])

# refactor update 2359
