from rest_framework import serializers

from apps.core.exceptions import ResourceUnavailableError
from apps.routes.models import Route, RouteStop


class RouteStopSerializer(serializers.ModelSerializer):
    stop_name = serializers.CharField(source="bus_stop.name", read_only=True)
    stop_code = serializers.CharField(source="bus_stop.code", read_only=True)
    latitude = serializers.DecimalField(
        source="bus_stop.latitude", max_digits=9, decimal_places=6, read_only=True
    )
    longitude = serializers.DecimalField(
        source="bus_stop.longitude", max_digits=9, decimal_places=6, read_only=True
    )

    class Meta:
        model = RouteStop
        fields = [
            "id",
            "route",
            "bus_stop",
            "stop_name",
            "stop_code",
            "latitude",
            "longitude",
            "sequence_order",
            "pickup_time",
            "dropoff_time",
            "distance_from_start_km",
        ]


class RouteSerializer(serializers.ModelSerializer):
    seat_capacity = serializers.ReadOnlyField()
    occupied_seats = serializers.ReadOnlyField()
    available_seats = serializers.ReadOnlyField()
    vehicle_code = serializers.CharField(
        source="assigned_vehicle.fleet_code", read_only=True, default=None
    )
    vehicle_reg = serializers.CharField(
        source="assigned_vehicle.registration_number", read_only=True, default=None
    )
    driver_name = serializers.CharField(
        source="assigned_driver.user.full_name", read_only=True, default=None
    )
    attendant_name = serializers.CharField(
        source="assigned_attendant.user.full_name", read_only=True, default=None
    )
    stops = RouteStopSerializer(source="route_stops", many=True, read_only=True)

    class Meta:
        model = Route
        fields = [
            "id",
            "school",
            "code",
            "name",
            "description",
            "start_point",
            "end_point",
            "distance_km",
            "estimated_duration_minutes",
            "assigned_vehicle",
            "vehicle_code",
            "vehicle_reg",
            "assigned_driver",
            "driver_name",
            "assigned_attendant",
            "attendant_name",
            "seat_capacity",
            "occupied_seats",
            "available_seats",
            "is_active",
            "stops",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
        extra_kwargs = {"school": {"required": False}}

    def validate_assigned_vehicle(self, vehicle):
        if vehicle and not vehicle.is_operational:
            raise ResourceUnavailableError(
                f"Vehicle {vehicle.fleet_code} is '{vehicle.status}' and cannot be assigned to a route."
            )
        return vehicle

    def validate_assigned_driver(self, driver):
        if driver and not driver.is_license_valid:
            raise serializers.ValidationError(
                f"Driver {driver.user.full_name}'s license expired on {driver.license_expiry}."
            )
        if driver and driver.employment_status != "active":
            raise serializers.ValidationError(
                f"Driver {driver.user.full_name} is not active ({driver.employment_status})."
            )
        return driver
