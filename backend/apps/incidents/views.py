import uuid

from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasPermission, SchoolIsolationMixin
from apps.incidents.models import Incident, IncidentNote
from apps.incidents.serializers import IncidentNoteSerializer, IncidentSerializer
from apps.notifications.services import NotificationService


class IncidentViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = IncidentSerializer
    filterset_fields = ["school", "incident_type", "severity", "status", "vehicle", "route"]
    search_fields = ["incident_code", "title", "description", "location_description"]
    ordering_fields = ["occurred_at", "severity", "status"]

    def get_queryset(self):
        qs = Incident.objects.select_related(
            "vehicle", "route", "trip", "reported_by", "assigned_responder"
        ).prefetch_related("notes__author")
        return self.get_school_scoped_queryset(qs)

    def get_permissions(self):
        if self.action in ("create",):
            return [IsAuthenticated(), HasPermission("incidents.report")]
        if self.action in ("update", "partial_update", "destroy", "resolve", "notify_parents"):
            return [IsAuthenticated(), HasPermission("incidents.manage")]
        return [IsAuthenticated(), HasPermission("incidents.view")]

    def perform_create(self, serializer):
        code = f"INC-{timezone.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:5].upper()}"
        school = self.request.user.school
        route = serializer.validated_data.get("route")
        vehicle = serializer.validated_data.get("vehicle")
        if not school and route:
            school = route.school
        if not school and vehicle:
            school = vehicle.school
        incident = serializer.save(
            school=school,
            incident_code=code,
            reported_by=self.request.user,
        )
        if incident.route and incident.severity in (
            Incident.Severity.HIGH,
            Incident.Severity.CRITICAL,
        ):
            NotificationService.notify_route_parents(
                route=incident.route,
                event_type="incident.emergency",
                title=f"Transport Alert ({incident.severity.upper()}): {incident.title}",
                message=incident.description,
            )
            incident.parents_notified = True
            incident.save(update_fields=["parents_notified"])

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        incident = self.get_object()
        incident.status = Incident.Status.RESOLVED
        incident.resolved_at = timezone.now()
        incident.resolution_notes = request.data.get("resolution_notes", incident.resolution_notes)
        incident.save(update_fields=["status", "resolved_at", "resolution_notes", "updated_at"])
        return Response(IncidentSerializer(incident).data)

    @action(detail=True, methods=["post"], url_path="notify-parents")
    def notify_parents(self, request, pk=None):
        incident = self.get_object()
        if not incident.route:
            return Response({"detail": "Incident is not linked to a route."}, status=400)
        count = NotificationService.notify_route_parents(
            route=incident.route,
            event_type="incident.alert",
            title=f"Transport Alert: {incident.title}",
            message=request.data.get("message", incident.description),
        )
        incident.parents_notified = True
        incident.save(update_fields=["parents_notified"])
        return Response({"notified_count": count})

    @action(detail=True, methods=["post"], url_path="add-note")
    def add_note(self, request, pk=None):
        incident = self.get_object()
        note = IncidentNote.objects.create(
            incident=incident,
            author=request.user,
            note=request.data.get("note", ""),
            is_internal=request.data.get("is_internal", True),
        )
        return Response(IncidentNoteSerializer(note).data, status=201)
