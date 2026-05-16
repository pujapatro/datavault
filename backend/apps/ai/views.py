from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.ai.explainer import explain_incident, weekly_report_text
from apps.incidents.models import Incident
from apps.incidents.serializers import IncidentSerializer


class ExplainIncidentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        incident_id = request.data.get("incident_id")
        incident = Incident.objects.filter(id=incident_id).select_related(
            "datasource", "rule_result", "drift_result", "schema_change"
        ).first()
        if not incident:
            return Response({"detail": "Incident not found"}, status=404)
        explanation = explain_incident(incident)
        incident.ai_explanation = explanation
        incident.save(update_fields=["ai_explanation"])
        return Response(IncidentSerializer(incident).data)


class WeeklyReportTextView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        days = int(request.data.get("days", 7))
        return Response({"summary": weekly_report_text(days)})

# refactor update 8843
