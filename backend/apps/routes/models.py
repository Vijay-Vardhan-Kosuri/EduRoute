"""Route and RouteStop models with capacity and distance calculation."""

from django.db import models

from apps.core.models import SchoolScopedModel, TimeStampedModel
from apps.core.validators import haversine_distance_km


class Route(SchoolScopedModel):
    code = models.CharField(max_length=32, db_index=True)
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    start_point = models.CharField(max_length=200)
    end_point = models.CharField(max_length=200)
    distance_km = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    estimated_duration_minutes = models.PositiveSmallIntegerField(default=45)
    assigned_vehicle = models.ForeignKey(
        "vehicles.Vehicle",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_routes",
    )
    assigned_driver = models.ForeignKey(
        "staff.DriverProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_routes",
    )
    assigned_attendant = models.ForeignKey(
        "staff.AttendantProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_routes",
    )
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "routes"
        unique_together = ("school", "code")
        ordering = ["code", "name"]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"

    @property
    def seat_capacity(self) -> int:
        return self.assigned_vehicle.seating_capacity if self.assigned_vehicle else 0

    @property
    def occupied_seats(self) -> int:
        return self.allocations.filter(is_active=True, is_deleted=False).count()

    @property
    def available_seats(self) -> int:
        return max(0, self.seat_capacity - self.occupied_seats)

    def recalculate_distance(self) -> float:
        ordered = list(self.route_stops.select_related("bus_stop").order_by("sequence_order"))
        total = 0.0
        for i in range(len(ordered) - 1):
            a = ordered[i].bus_stop
            b = ordered[i + 1].bus_stop
            total += haversine_distance_km(
                float(a.latitude), float(a.longitude), float(b.latitude), float(b.longitude)
            )
        self.distance_km = round(total, 2)
        self.estimated_duration_minutes = max(15, int(total * 3.2))
        self.save(update_fields=["distance_km", "estimated_duration_minutes", "updated_at"])
        return self.distance_km


class RouteStop(TimeStampedModel):
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name="route_stops")
    bus_stop = models.ForeignKey(
        "stops.BusStop", on_delete=models.CASCADE, related_name="stop_routes"
    )
    sequence_order = models.PositiveSmallIntegerField()
    pickup_time = models.TimeField(null=True, blank=True)
    dropoff_time = models.TimeField(null=True, blank=True)
    distance_from_start_km = models.DecimalField(max_digits=7, decimal_places=2, default=0)

    class Meta:
        db_table = "route_stops"
        unique_together = (("route", "bus_stop"), ("route", "sequence_order"))
        ordering = ["route", "sequence_order"]

    def __str__(self) -> str:
        return f"{self.route.code} #{self.sequence_order} - {self.bus_stop.name}"
