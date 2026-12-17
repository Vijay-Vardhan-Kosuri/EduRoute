"""Trip, TripAssignment, and TripStatusLog models."""

from django.conf import settings
from django.db import models

from apps.core.models import SchoolScopedModel, TimeStampedModel


class Trip(SchoolScopedModel):
    class Direction(models.TextChoices):
        MORNING_PICKUP = "morning_pickup", "Morning Pickup"
        AFTERNOON_DROPOFF = "afternoon_dropoff", "Afternoon Drop-off"
        SPECIAL = "special", "Special Trip"

    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        READY = "ready", "Ready"
        IN_PROGRESS = "in_progress", "In Progress"
        DELAYED = "delayed", "Delayed"
        PAUSED = "paused", "Paused"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    trip_code = models.CharField(max_length=40, unique=True, db_index=True)
    route = models.ForeignKey("routes.Route", on_delete=models.CASCADE, related_name="trips")
    vehicle = models.ForeignKey("vehicles.Vehicle", on_delete=models.PROTECT, related_name="trips")
    driver = models.ForeignKey(
        "staff.DriverProfile", on_delete=models.PROTECT, related_name="trips"
    )
    attendant = models.ForeignKey(
        "staff.AttendantProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="trips",
    )
    service_date = models.DateField(db_index=True)
    direction = models.CharField(
        max_length=24, choices=Direction.choices, default=Direction.MORNING_PICKUP
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.SCHEDULED, db_index=True
    )
    scheduled_start = models.DateTimeField()
    scheduled_end = models.DateTimeField(null=True, blank=True)
    actual_start = models.DateTimeField(null=True, blank=True)
    actual_end = models.DateTimeField(null=True, blank=True)
    current_stop = models.ForeignKey(
        "stops.BusStop", on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    delay_minutes = models.PositiveSmallIntegerField(default=0)
    delay_reason = models.CharField(max_length=255, blank=True)
    route_deviation_noted = models.BooleanField(default=False)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "trips"
        ordering = ["-service_date", "-scheduled_start"]

    def __str__(self) -> str:
        return f"{self.trip_code} ({self.route.code} - {self.status})"


class TripAssignment(TimeStampedModel):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name="assignments")
    vehicle = models.ForeignKey("vehicles.Vehicle", on_delete=models.PROTECT)
    driver = models.ForeignKey("staff.DriverProfile", on_delete=models.PROTECT)
    attendant = models.ForeignKey(
        "staff.AttendantProfile", on_delete=models.SET_NULL, null=True, blank=True
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "trip_assignments"
        ordering = ["-created_at"]


class TripStatusLog(TimeStampedModel):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name="status_logs")
    from_status = models.CharField(max_length=20, blank=True)
    to_status = models.CharField(max_length=20)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    remarks = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "trip_status_logs"
        ordering = ["-created_at"]
