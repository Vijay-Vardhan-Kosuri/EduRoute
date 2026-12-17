"""Incident and IncidentNote models for breakdowns, accidents, and safety alerts."""

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import SchoolScopedModel, TimeStampedModel
from apps.core.validators import validate_latitude, validate_longitude


class Incident(SchoolScopedModel):
    class IncidentType(models.TextChoices):
        BREAKDOWN = "breakdown", "Vehicle Breakdown"
        ACCIDENT = "accident", "Accident"
        SAFETY = "safety", "Student Safety Incident"
        DELAY = "delay", "Severe Delay"
        MEDICAL = "medical", "Medical Emergency"
        OTHER = "other", "Other"

    class Severity(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        CRITICAL = "critical", "Critical Emergency"

    class Status(models.TextChoices):
        REPORTED = "reported", "Reported"
        ACKNOWLEDGED = "acknowledged", "Acknowledged"
        IN_PROGRESS = "in_progress", "In Progress"
        RESOLVED = "resolved", "Resolved"
        CLOSED = "closed", "Closed"

    incident_code = models.CharField(max_length=40, unique=True, db_index=True)
    incident_type = models.CharField(max_length=24, choices=IncidentType.choices, db_index=True)
    severity = models.CharField(
        max_length=16, choices=Severity.choices, default=Severity.MEDIUM, db_index=True
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.REPORTED, db_index=True
    )
    title = models.CharField(max_length=180)
    description = models.TextField()
    vehicle = models.ForeignKey(
        "vehicles.Vehicle",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="incidents",
    )
    route = models.ForeignKey(
        "routes.Route", on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents"
    )
    trip = models.ForeignKey(
        "trips.Trip", on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents"
    )
    student = models.ForeignKey(
        "students.Student",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="incidents",
    )
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True, validators=[validate_latitude]
    )
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True, validators=[validate_longitude]
    )
    location_description = models.CharField(max_length=255, blank=True)
    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="reported_incidents",
    )
    assigned_responder = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_incidents",
    )
    occurred_at = models.DateTimeField(default=timezone.now)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolution_notes = models.TextField(blank=True)
    parents_notified = models.BooleanField(default=False)

    class Meta:
        db_table = "incidents"
        ordering = ["-occurred_at"]

    def __str__(self) -> str:
        return f"{self.incident_code} - {self.title} ({self.severity})"


class IncidentNote(TimeStampedModel):
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name="notes")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    note = models.TextField()
    is_internal = models.BooleanField(default=True)

    class Meta:
        db_table = "incident_notes"
        ordering = ["created_at"]
