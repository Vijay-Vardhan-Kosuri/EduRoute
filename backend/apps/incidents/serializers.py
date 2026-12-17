from rest_framework import serializers

from apps.incidents.models import Incident, IncidentNote


class IncidentNoteSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.full_name", read_only=True, default=None)

    class Meta:
        model = IncidentNote
        fields = ["id", "incident", "author", "author_name", "note", "is_internal", "created_at"]
        read_only_fields = ["id", "author", "created_at"]


class IncidentSerializer(serializers.ModelSerializer):
    vehicle_code = serializers.CharField(source="vehicle.fleet_code", read_only=True, default=None)
    route_code = serializers.CharField(source="route.code", read_only=True, default=None)
    reported_by_name = serializers.CharField(
        source="reported_by.full_name", read_only=True, default=None
    )
    responder_name = serializers.CharField(
        source="assigned_responder.full_name", read_only=True, default=None
    )
    notes = IncidentNoteSerializer(many=True, read_only=True)

    class Meta:
        model = Incident
        fields = [
            "id",
            "school",
            "incident_code",
            "incident_type",
            "severity",
            "status",
            "title",
            "description",
            "vehicle",
            "vehicle_code",
            "route",
            "route_code",
            "trip",
            "student",
            "latitude",
            "longitude",
            "location_description",
            "reported_by",
            "reported_by_name",
            "assigned_responder",
            "responder_name",
            "occurred_at",
            "resolved_at",
            "resolution_notes",
            "parents_notified",
            "notes",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "school",
            "incident_code",
            "reported_by",
            "resolved_at",
            "created_at",
        ]
