from django.utils import timezone
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.incidents.models import Incident, IncidentComment
from apps.incidents.serializers import IncidentCommentSerializer, IncidentSerializer


class IncidentListCreateView(generics.ListCreateAPIView):
    serializer_class = IncidentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Incident.objects.select_related("datasource", "assigned_to").all()
        st = self.request.query_params.get("status")
        sev = self.request.query_params.get("severity")
        ds = self.request.query_params.get("datasource")
        if st:
            qs = qs.filter(status=st)
        if sev:
            qs = qs.filter(severity=sev)
        if ds:
            qs = qs.filter(datasource_id=ds)
        return qs


class IncidentDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = IncidentSerializer
    permission_classes = [IsAuthenticated]
    queryset = Incident.objects.select_related("datasource", "assigned_to").all()


class IncidentResolveView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        incident = Incident.objects.filter(pk=pk).first()
        if not incident:
            return Response({"detail": "Not found"}, status=404)
        incident.status = Incident.Status.RESOLVED
        incident.resolved_at = timezone.now()
        incident.save(update_fields=["status", "resolved_at"])
        return Response(IncidentSerializer(incident).data)


class IncidentCommentsView(generics.ListCreateAPIView):
    serializer_class = IncidentCommentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return IncidentComment.objects.filter(
            incident_id=self.kwargs["pk"]
        ).select_related("author")

    def perform_create(self, serializer):
        serializer.save(incident_id=self.kwargs["pk"], author=self.request.user)

# refactor update 6537
