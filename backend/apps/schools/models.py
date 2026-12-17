"""School, AcademicYear, and SchoolSetting models."""

from django.db import models

from apps.core.models import SoftDeleteModel, TimeStampedModel
from apps.core.validators import validate_latitude, validate_longitude, validate_phone


class School(SoftDeleteModel):
    code = models.CharField(max_length=32, unique=True, db_index=True)
    name = models.CharField(max_length=200)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, default="India")
    phone = models.CharField(max_length=30, validators=[validate_phone])
    email = models.EmailField()
    website = models.URLField(blank=True)
    principal_name = models.CharField(max_length=150, blank=True)
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True, validators=[validate_latitude]
    )
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True, validators=[validate_longitude]
    )
    timezone = models.CharField(max_length=64, default="UTC")
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "schools"
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class AcademicYear(TimeStampedModel):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name="academic_years")
    name = models.CharField(max_length=64)
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False, db_index=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "academic_years"
        unique_together = ("school", "name")
        ordering = ["-start_date"]

    def __str__(self) -> str:
        return f"{self.school.code} - {self.name}"


class SchoolSetting(TimeStampedModel):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name="settings")
    key = models.CharField(max_length=100)
    value = models.JSONField(default=dict)
    description = models.CharField(max_length=255, blank=True)
    is_public = models.BooleanField(default=False)

    class Meta:
        db_table = "school_settings"
        unique_together = ("school", "key")
        ordering = ["key"]

    def __str__(self) -> str:
        return f"{self.school.code}:{self.key}"


class SystemSetting(TimeStampedModel):
    key = models.CharField(max_length=100, unique=True, db_index=True)
    value = models.JSONField(default=dict)
    category = models.CharField(max_length=50, default="general", db_index=True)
    description = models.CharField(max_length=255, blank=True)
    is_sensitive = models.BooleanField(default=False)

    class Meta:
        db_table = "system_settings"
        ordering = ["category", "key"]

    def __str__(self) -> str:
        return self.key
