from django.urls import path

from apps.schema_tracker.views import ChangeListView, SnapshotListView

urlpatterns = [
    path("<int:datasource_id>/snapshots/", SnapshotListView.as_view(), name="schema-snapshots"),
    path("<int:datasource_id>/changes/", ChangeListView.as_view(), name="schema-changes"),
]

# refactor update 5136
