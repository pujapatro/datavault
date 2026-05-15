from django.urls import path

from apps.connectors.views import ConnectorRunListView

urlpatterns = [
    path("runs/<int:datasource_id>/", ConnectorRunListView.as_view(), name="connector-runs"),
]

# refactor update 2317
