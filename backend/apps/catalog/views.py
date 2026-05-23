from rest_framework import generics

from apps.catalog.models import DataCatalogEntry, DataSource
from apps.catalog.serializers import DataCatalogEntrySerializer, DataSourceSerializer
from apps.users.permissions import ReadOnlyOrSteward


class DataSourceListCreateView(generics.ListCreateAPIView):
    serializer_class = DataSourceSerializer
    permission_classes = [ReadOnlyOrSteward]

    def get_queryset(self):
        qs = DataSource.objects.select_related("owner").all()
        ct = self.request.query_params.get("connector_type")
        sens = self.request.query_params.get("sensitivity")
        tag = self.request.query_params.get("tag")
        if ct:
            qs = qs.filter(connector_type=ct)
        if sens:
            qs = qs.filter(sensitivity=sens)
        if tag:
            qs = qs.filter(tags__contains=tag)
        return qs

    def perform_create(self, serializer):
        owner = serializer.validated_data.get("owner") or self.request.user
        serializer.save(owner=owner)


class DataSourceDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = DataSourceSerializer
    permission_classes = [ReadOnlyOrSteward]
    queryset = DataSource.objects.select_related("owner").all()


class CatalogEntryListView(generics.ListCreateAPIView):
    serializer_class = DataCatalogEntrySerializer
    permission_classes = [ReadOnlyOrSteward]

    def get_queryset(self):
        return DataCatalogEntry.objects.filter(
            datasource_id=self.kwargs["datasource_id"]
        )

    def perform_create(self, serializer):
        serializer.save(
            datasource_id=self.kwargs["datasource_id"], updated_by=self.request.user
        )

# refactor update 8100
