from django.urls import path

from apps.drift.views import DriftColumnView, DriftForecastView, DriftListView

urlpatterns = [
    path("<int:datasource_id>/", DriftListView.as_view(), name="drift-list"),
    path("<int:datasource_id>/forecast/", DriftForecastView.as_view(), name="drift-forecast"),
    path("<int:datasource_id>/<str:column_name>/", DriftColumnView.as_view(), name="drift-column"),
]

# refactor update 8665
