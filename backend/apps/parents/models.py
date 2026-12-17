"""ParentProfile, StudentGuardian, AbsenceReport, TransportRequest, and NotificationPreference."""

from django.conf import settings
from django.db import models

from apps.core.models import SchoolScopedModel, TimeStampedModel
from apps.core.validators import validate_phone


class ParentProfile(SchoolScopedModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="parent_profile"
    )
    alternate_phone = models.CharField(max_length=30, blank=True, validators=[validate_phone])
    occupation = models.CharField(max_length=100, blank=True)
    address = models.TextField(blank=True)
    emergency_contact_name = models.CharField(max_length=120, blank=True)
    emergency_contact_phone = models.CharField(
        max_length=30, blank=True, validators=[validate_phone]
    )

    class Meta:
        db_table = "parents"
        ordering = ["user__first_name", "user__last_name"]

    def __str__(self) -> str:
        return f"Parent: {self.user.full_name}"


class StudentGuardian(TimeStampedModel):
    class Relationship(models.TextChoices):
        FATHER = "father", "Father"
        MOTHER = "mother", "Mother"
        GUARDIAN = "guardian", "Guardian"
        GRANDPARENT = "grandparent", "Grandparent"
        OTHER = "other", "Other"

    student = models.ForeignKey(
        "students.Student", on_delete=models.CASCADE, related_name="guardian_links"
    )
    parent = models.ForeignKey(
        ParentProfile, on_delete=models.CASCADE, related_name="student_links"
    )
    relationship = models.CharField(
        max_length=20, choices=Relationship.choices, default=Relationship.GUARDIAN
    )
    is_primary = models.BooleanField(default=False)
    can_pickup = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "student_guardians"
        unique_together = ("student", "parent")

    def __str__(self) -> str:
        return f"{self.parent.user.full_name} ({self.relationship}) -> {self.student.full_name}"


class ParentAbsenceReport(SchoolScopedModel):
    class Shift(models.TextChoices):
        MORNING = "morning", "Morning Pickup"
        AFTERNOON = "afternoon", "Afternoon Drop-off"
        BOTH = "both", "Full Day"

    student = models.ForeignKey(
        "students.Student", on_delete=models.CASCADE, related_name="absence_reports"
    )
    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="absence_reports"
    )
    absence_date = models.DateField(db_index=True)
    shift = models.CharField(max_length=16, choices=Shift.choices, default=Shift.BOTH)
    reason = models.TextField(blank=True)
    acknowledged = models.BooleanField(default=False)

    class Meta:
        db_table = "parent_absence_reports"
        ordering = ["-absence_date", "-created_at"]


class TransportRequest(SchoolScopedModel):
    class RequestType(models.TextChoices):
        STOP_CHANGE = "stop_change", "Stop Change"
        TEMPORARY_ROUTE = "temporary_route", "Temporary Route Change"
        ENROLLMENT = "enrollment", "New Enrollment"
        CANCELLATION = "cancellation", "Transport Cancellation"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        CANCELLED = "cancelled", "Cancelled"

    student = models.ForeignKey(
        "students.Student", on_delete=models.CASCADE, related_name="transport_requests"
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="transport_requests"
    )
    request_type = models.CharField(max_length=32, choices=RequestType.choices)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True
    )
    details = models.TextField()
    effective_date = models.DateField(null=True, blank=True)
    review_notes = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_transport_requests",
    )

    class Meta:
        db_table = "transport_requests"
        ordering = ["-created_at"]
