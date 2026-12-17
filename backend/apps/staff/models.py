"""DriverProfile, AttendantProfile, StaffAttendance, and DriverPerformanceRecord models."""

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import SchoolScopedModel, TimeStampedModel
from apps.core.validators import validate_phone


class EmploymentStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    ON_LEAVE = "on_leave", "On Leave"
    SUSPENDED = "suspended", "Suspended"
    INACTIVE = "inactive", "Inactive"


class DriverProfile(SchoolScopedModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="driver_profile"
    )
    employee_id = models.CharField(max_length=40, db_index=True)
    license_number = models.CharField(max_length=64, unique=True, db_index=True)
    license_category = models.CharField(max_length=32, default="Heavy Passenger")
    license_expiry = models.DateField(db_index=True)
    experience_years = models.PositiveSmallIntegerField(default=0)
    address = models.TextField(blank=True)
    emergency_contact_name = models.CharField(max_length=120, blank=True)
    emergency_contact_phone = models.CharField(
        max_length=30, blank=True, validators=[validate_phone]
    )
    employment_status = models.CharField(
        max_length=20,
        choices=EmploymentStatus.choices,
        default=EmploymentStatus.ACTIVE,
        db_index=True,
    )
    is_available = models.BooleanField(default=True, db_index=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=5.00)

    class Meta:
        db_table = "drivers"
        unique_together = ("school", "employee_id")
        ordering = ["user__first_name", "user__last_name"]

    def __str__(self) -> str:
        return f"Driver: {self.user.full_name} ({self.license_number})"

    @property
    def is_license_valid(self) -> bool:
        return self.license_expiry >= timezone.now().date()

    @property
    def can_take_trip(self) -> bool:
        return (
            self.employment_status == EmploymentStatus.ACTIVE
            and self.is_available
            and self.is_license_valid
        )


class AttendantProfile(SchoolScopedModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="attendant_profile"
    )
    employee_id = models.CharField(max_length=40, db_index=True)
    address = models.TextField(blank=True)
    emergency_contact_name = models.CharField(max_length=120, blank=True)
    emergency_contact_phone = models.CharField(
        max_length=30, blank=True, validators=[validate_phone]
    )
    first_aid_certified = models.BooleanField(default=False)
    employment_status = models.CharField(
        max_length=20,
        choices=EmploymentStatus.choices,
        default=EmploymentStatus.ACTIVE,
        db_index=True,
    )
    is_available = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "attendants"
        unique_together = ("school", "employee_id")
        ordering = ["user__first_name", "user__last_name"]

    def __str__(self) -> str:
        return f"Attendant: {self.user.full_name} ({self.employee_id})"


class StaffAttendance(SchoolScopedModel):
    class Status(models.TextChoices):
        PRESENT = "present", "Present"
        ABSENT = "absent", "Absent"
        LATE = "late", "Late"
        ON_LEAVE = "on_leave", "On Leave"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="staff_attendance"
    )
    attendance_date = models.DateField(db_index=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PRESENT)
    check_in_time = models.TimeField(null=True, blank=True)
    check_out_time = models.TimeField(null=True, blank=True)
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "staff_attendance"
        unique_together = ("user", "attendance_date")
        ordering = ["-attendance_date"]


class DriverPerformanceRecord(TimeStampedModel):
    driver = models.ForeignKey(
        DriverProfile, on_delete=models.CASCADE, related_name="performance_records"
    )
    period_label = models.CharField(max_length=40)
    on_time_rate = models.DecimalField(max_digits=5, decimal_places=2, default=100.00)
    trips_completed = models.PositiveIntegerField(default=0)
    incidents_count = models.PositiveIntegerField(default=0)
    score = models.DecimalField(max_digits=4, decimal_places=2, default=5.00)
    remarks = models.TextField(blank=True)

    class Meta:
        db_table = "driver_performance_records"
        ordering = ["-created_at"]
