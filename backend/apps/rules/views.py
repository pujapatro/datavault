from rest_framework import generics

from apps.rules.models import DQRule, RuleResult
from apps.rules.serializers import DQRuleSerializer, RuleResultSerializer
from apps.users.permissions import ReadOnlyOrSteward


class RuleListCreateView(generics.ListCreateAPIView):
    serializer_class = DQRuleSerializer
    permission_classes = [ReadOnlyOrSteward]

    def get_queryset(self):
        return DQRule.objects.filter(datasource_id=self.kwargs["datasource_id"])

    def perform_create(self, serializer):
        serializer.save(
            datasource_id=self.kwargs["datasource_id"], created_by=self.request.user
        )


class RuleDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = DQRuleSerializer
    permission_classes = [ReadOnlyOrSteward]
    queryset = DQRule.objects.all()


class RuleResultsView(generics.ListAPIView):
    serializer_class = RuleResultSerializer
    permission_classes = [ReadOnlyOrSteward]

    def get_queryset(self):
        return RuleResult.objects.filter(
            rule__datasource_id=self.kwargs["datasource_id"]
        ).select_related("rule")

# refactor update 3402
