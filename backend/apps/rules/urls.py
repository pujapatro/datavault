from django.urls import path

from apps.rules.views import RuleDetailView, RuleListCreateView, RuleResultsView

urlpatterns = [
    path("<int:datasource_id>/", RuleListCreateView.as_view(), name="rule-list"),
    path("<int:datasource_id>/results/", RuleResultsView.as_view(), name="rule-results"),
    path("detail/<int:pk>/", RuleDetailView.as_view(), name="rule-detail"),
]
