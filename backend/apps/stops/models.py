"""BusStop model with GPS coordinates and zone info."""

from django.db import models

from apps.core.models import SchoolScopedModel
from apps.core.validators import validate_latitude, validate_longitude


class BusStop(SchoolScopedModel):
    code = models.CharField(max_length=32, db_index=True)
    name = models.CharField(max_length=150)
    landmark = models.CharField(max_length=200, blank=True)
    zone = models.CharField(max_length=64, blank=True, db_index=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, validators=[validate_latitude])
    longitude = models.DecimalField(max_digits=9, decimal_places=6, validators=[validate_longitude])
    default_pickup_time = models.TimeField(null=True, blank=True)
    default_dropoff_time = models.TimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "bus_stops"
        unique_together = ("school", "code")
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"
