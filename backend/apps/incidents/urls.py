from django.urls import path

from apps.incidents.views import (
    IncidentCommentsView,
    IncidentDetailView,
    IncidentListCreateView,
    IncidentResolveView,
)

urlpatterns = [
    path("", IncidentListCreateView.as_view(), name="incident-list"),
    path("<int:pk>/", IncidentDetailView.as_view(), name="incident-detail"),
    path("<int:pk>/resolve/", IncidentResolveView.as_view(), name="incident-resolve"),
    path("<int:pk>/comments/", IncidentCommentsView.as_view(), name="incident-comments"),
]
