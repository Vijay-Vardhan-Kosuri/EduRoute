"""Vehicle, VehicleDocument, and FuelRecord models."""

from django.db import models
from django.utils import timezone

from apps.core.models import SchoolScopedModel, TimeStampedModel
from apps.core.validators import validate_file_upload, validate_positive_decimal


class Vehicle(SchoolScopedModel):
    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        ASSIGNED = "assigned", "Assigned"
        ON_TRIP = "on_trip", "On Trip"
        UNDER_MAINTENANCE = "under_maintenance", "Under Maintenance"
        OUT_OF_SERVICE = "out_of_service", "Out of Service"

    class FuelType(models.TextChoices):
        DIESEL = "diesel", "Diesel"
        PETROL = "petrol", "Petrol"
        CNG = "cng", "CNG"
        ELECTRIC = "electric", "Electric"
        HYBRID = "hybrid", "Hybrid"

    class Category(models.TextChoices):
        SCHOOL_BUS = "school_bus", "School Bus"
        MINI_BUS = "mini_bus", "Mini Bus"
        VAN = "van", "Van"
        SHUTTLE = "shuttle", "Shuttle"

    registration_number = models.CharField(max_length=40, unique=True, db_index=True)
    fleet_code = models.CharField(max_length=32, db_index=True)
    manufacturer = models.CharField(max_length=80)
    model = models.CharField(max_length=80)
    year = models.PositiveSmallIntegerField(default=2022)
    category = models.CharField(
        max_length=24, choices=Category.choices, default=Category.SCHOOL_BUS
    )
    fuel_type = models.CharField(max_length=16, choices=FuelType.choices, default=FuelType.DIESEL)
    seating_capacity = models.PositiveSmallIntegerField()
    odometer_km = models.DecimalField(
        max_digits=10, decimal_places=2, default=0, validators=[validate_positive_decimal]
    )
    gps_device_id = models.CharField(max_length=100, blank=True, db_index=True)
    has_gps = models.BooleanField(default=True)
    insurance_number = models.CharField(max_length=80, blank=True)
    insurance_expiry = models.DateField(null=True, blank=True, db_index=True)
    registration_expiry = models.DateField(null=True, blank=True)
    fitness_certificate_expiry = models.DateField(null=True, blank=True)
    pollution_certificate_expiry = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=24, choices=Status.choices, default=Status.AVAILABLE, db_index=True
    )
    photo = models.ImageField(
        upload_to="vehicles/photos/", null=True, blank=True, validators=[validate_file_upload]
    )
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "vehicles"
        unique_together = ("school", "fleet_code")
        ordering = ["fleet_code", "registration_number"]

    def __str__(self) -> str:
        return f"{self.fleet_code} - {self.registration_number} ({self.seating_capacity} seats)"

    @property
    def is_operational(self) -> bool:
        return self.status in (self.Status.AVAILABLE, self.Status.ASSIGNED)

    @property
    def has_expiring_documents(self) -> bool:
        today = timezone.now().date()
        for dt in (
            self.insurance_expiry,
            self.registration_expiry,
            self.fitness_certificate_expiry,
            self.pollution_certificate_expiry,
        ):
            if dt and (dt - today).days <= 30:
                return True
        return False


class VehicleDocument(TimeStampedModel):
    class DocType(models.TextChoices):
        INSURANCE = "insurance", "Insurance"
        REGISTRATION = "registration", "Registration"
        FITNESS = "fitness", "Fitness Certificate"
        POLLUTION = "pollution", "Pollution Certificate"
        PERMIT = "permit", "Route Permit"
        OTHER = "other", "Other"

    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name="documents")
    doc_type = models.CharField(max_length=24, choices=DocType.choices)
    document_number = models.CharField(max_length=80)
    issued_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True, db_index=True)
    file = models.FileField(
        upload_to="vehicles/documents/", null=True, blank=True, validators=[validate_file_upload]
    )
    remarks = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "vehicle_documents"
        ordering = ["expiry_date"]


class FuelRecord(TimeStampedModel):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name="fuel_records")
    filled_date = models.DateField(db_index=True)
    liters = models.DecimalField(
        max_digits=8, decimal_places=2, validators=[validate_positive_decimal]
    )
    cost_total = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[validate_positive_decimal]
    )
    odometer_km = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[validate_positive_decimal]
    )
    vendor = models.CharField(max_length=120, blank=True)
    receipt_number = models.CharField(max_length=80, blank=True)

    class Meta:
        db_table = "fuel_records"
        ordering = ["-filled_date", "-created_at"]
