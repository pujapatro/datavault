from django.urls import path

from apps.catalog.views import (
    CatalogEntryListView,
    DataSourceDetailView,
    DataSourceListCreateView,
)

urlpatterns = [
    path("datasources/", DataSourceListCreateView.as_view(), name="datasource-list"),
    path("datasources/<int:pk>/", DataSourceDetailView.as_view(), name="datasource-detail"),
    path("entries/<int:datasource_id>/", CatalogEntryListView.as_view(), name="catalog-entries"),
]
