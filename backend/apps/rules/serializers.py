from rest_framework import serializers

from apps.rules.models import DQRule, RuleResult


class DQRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = DQRule
        fields = ["id", "datasource", "name", "rule_type", "column_name", "severity",
                  "threshold", "sql_assertion", "is_enabled", "created_by", "created_at"]
        read_only_fields = ["id", "created_at", "created_by", "datasource"]


class RuleResultSerializer(serializers.ModelSerializer):
    rule_name = serializers.CharField(source="rule.name", read_only=True)
    severity = serializers.CharField(source="rule.severity", read_only=True)

    class Meta:
        model = RuleResult
        fields = ["id", "rule", "rule_name", "severity", "profiling_run", "passed",
                  "actual_value", "threshold_value", "evaluated_at", "failure_message"]
