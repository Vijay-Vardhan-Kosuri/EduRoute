"""GPSDevice and GPSLocation models with clear simulated vs hardware tagging."""

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import SchoolScopedModel, TimeStampedModel
from apps.core.validators import validate_latitude, validate_longitude


class GPSDevice(SchoolScopedModel):
    class Provider(models.TextChoices):
        SIMULATED = "simulated", "Simulated (Development)"
        TELTONIKA = "teltonika", "Teltonika Hardware"
        TRACCAR = "traccar", "Traccar Server"
        BROWSER = "browser", "Driver Browser Geolocation"
        HTTP_ADAPTER = "http_adapter", "Generic HTTP Adapter"

    device_id = models.CharField(max_length=100, unique=True, db_index=True)
    vehicle = models.OneToOneField(
        "vehicles.Vehicle",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="gps_device_record",
    )
    provider = models.CharField(max_length=24, choices=Provider.choices, default=Provider.SIMULATED)
    is_simulated = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    last_heartbeat_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "gps_devices"
        ordering = ["device_id"]

    def __str__(self) -> str:
        tag = " [SIM]" if self.is_simulated else ""
        return f"{self.device_id}{tag}"


class GPSLocation(TimeStampedModel):
    vehicle = models.ForeignKey(
        "vehicles.Vehicle", on_delete=models.CASCADE, related_name="gps_locations"
    )
    trip = models.ForeignKey(
        "trips.Trip", on_delete=models.SET_NULL, null=True, blank=True, related_name="gps_locations"
    )
    latitude = models.DecimalField(max_digits=9, decimal_places=6, validators=[validate_latitude])
    longitude = models.DecimalField(max_digits=9, decimal_places=6, validators=[validate_longitude])
    speed_kmh = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    heading = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    accuracy_meters = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    source = models.CharField(max_length=24, default="simulated")
    is_simulated = models.BooleanField(default=True)
    recorded_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        db_table = "gps_locations"
        ordering = ["-recorded_at"]
        indexes = [
            models.Index(fields=["vehicle", "-recorded_at"]),
            models.Index(fields=["trip", "-recorded_at"]),
        ]

    @property
    def is_stale(self) -> bool:
        threshold = getattr(settings, "GPS_STALE_THRESHOLD_SECONDS", 120)
        return (timezone.now() - self.recorded_at).total_seconds() > threshold
