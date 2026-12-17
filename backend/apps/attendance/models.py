"""AttendanceRecord model tracking student boarding and drop-off per trip."""

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import SchoolScopedModel


class AttendanceRecord(SchoolScopedModel):
    class Status(models.TextChoices):
        BOARDED = "boarded", "Boarded"
        DROPPED_OFF = "dropped_off", "Dropped Off"
        ABSENT = "absent", "Absent"
        NOT_BOARDED = "not_boarded", "Not Boarded"
        NOT_DROPPED_OFF = "not_dropped_off", "Not Dropped Off"
        EXCUSED = "excused", "Excused"

    trip = models.ForeignKey(
        "trips.Trip", on_delete=models.CASCADE, related_name="attendance_records"
    )
    student = models.ForeignKey(
        "students.Student", on_delete=models.CASCADE, related_name="transport_attendance"
    )
    route = models.ForeignKey(
        "routes.Route", on_delete=models.CASCADE, related_name="attendance_records"
    )
    bus_stop = models.ForeignKey("stops.BusStop", on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(
        max_length=24, choices=Status.choices, default=Status.BOARDED, db_index=True
    )
    boarded_at = models.DateTimeField(null=True, blank=True)
    dropped_off_at = models.DateTimeField(null=True, blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    recorded_at = models.DateTimeField(default=timezone.now)
    notes = models.CharField(max_length=255, blank=True)
    missing_alert_sent = models.BooleanField(default=False)

    class Meta:
        db_table = "attendance_records"
        unique_together = ("trip", "student")
        ordering = ["-recorded_at"]

    def __str__(self) -> str:
        return f"{self.student.admission_number} on {self.trip.trip_code}: {self.status}"
