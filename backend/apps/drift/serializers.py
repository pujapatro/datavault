from rest_framework import serializers

from apps.drift.models import DriftForecast, DriftResult


class DriftResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = DriftResult
        fields = "__all__"


class DriftForecastSerializer(serializers.ModelSerializer):
    class Meta:
        model = DriftForecast
        fields = "__all__"

# refactor update 4175
