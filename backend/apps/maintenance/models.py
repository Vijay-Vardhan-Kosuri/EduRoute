"""MaintenanceRecord and VehicleInspection models."""

from django.conf import settings
from django.db import models

from apps.core.models import SchoolScopedModel, TimeStampedModel
from apps.core.validators import validate_positive_decimal


class MaintenanceRecord(SchoolScopedModel):
    class MaintenanceType(models.TextChoices):
        PREVENTIVE = "preventive", "Preventive Service"
        REPAIR = "repair", "Repair"
        INSPECTION = "inspection", "Safety Inspection"
        PARTS = "parts", "Parts Replacement"
        EMERGENCY = "emergency", "Emergency Breakdown"

    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    vehicle = models.ForeignKey(
        "vehicles.Vehicle", on_delete=models.CASCADE, related_name="maintenance_records"
    )
    maintenance_type = models.CharField(
        max_length=24, choices=MaintenanceType.choices, default=MaintenanceType.PREVENTIVE
    )
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    scheduled_date = models.DateField(db_index=True)
    completed_date = models.DateField(null=True, blank=True)
    vendor = models.CharField(max_length=150, blank=True)
    parts_replaced = models.TextField(blank=True)
    cost = models.DecimalField(
        max_digits=10, decimal_places=2, default=0, validators=[validate_positive_decimal]
    )
    odometer_km = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[validate_positive_decimal],
    )
    next_service_due = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.SCHEDULED, db_index=True
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        db_table = "vehicle_maintenance"
        ordering = ["-scheduled_date", "-created_at"]

    def __str__(self) -> str:
        return f"{self.vehicle.fleet_code} - {self.title} ({self.status})"


class VehicleInspection(TimeStampedModel):
    vehicle = models.ForeignKey(
        "vehicles.Vehicle", on_delete=models.CASCADE, related_name="inspections"
    )
    inspector = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    inspection_date = models.DateField()
    passed = models.BooleanField(default=True)
    brakes_ok = models.BooleanField(default=True)
    tires_ok = models.BooleanField(default=True)
    lights_ok = models.BooleanField(default=True)
    first_aid_ok = models.BooleanField(default=True)
    fire_extinguisher_ok = models.BooleanField(default=True)
    remarks = models.TextField(blank=True)

    class Meta:
        db_table = "vehicle_inspections"
        ordering = ["-inspection_date"]
