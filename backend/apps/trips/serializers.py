from rest_framework import serializers

from apps.trips.models import Trip, TripStatusLog


class TripStatusLogSerializer(serializers.ModelSerializer):
    changed_by_name = serializers.CharField(
        source="changed_by.full_name", read_only=True, default=None
    )

    class Meta:
        model = TripStatusLog
        fields = ["id", "from_status", "to_status", "changed_by_name", "remarks", "created_at"]


class TripSerializer(serializers.ModelSerializer):
    route_code = serializers.CharField(source="route.code", read_only=True)
    route_name = serializers.CharField(source="route.name", read_only=True)
    vehicle_code = serializers.CharField(source="vehicle.fleet_code", read_only=True)
    vehicle_reg = serializers.CharField(source="vehicle.registration_number", read_only=True)
    driver_name = serializers.CharField(source="driver.user.full_name", read_only=True)
    attendant_name = serializers.CharField(
        source="attendant.user.full_name", read_only=True, default=None
    )
    current_stop_name = serializers.CharField(
        source="current_stop.name", read_only=True, default=None
    )
    status_logs = TripStatusLogSerializer(many=True, read_only=True)

    class Meta:
        model = Trip
        fields = [
            "id",
            "school",
            "trip_code",
            "route",
            "route_code",
            "route_name",
            "vehicle",
            "vehicle_code",
            "vehicle_reg",
            "driver",
            "driver_name",
            "attendant",
            "attendant_name",
            "service_date",
            "direction",
            "status",
            "scheduled_start",
            "scheduled_end",
            "actual_start",
            "actual_end",
            "current_stop",
            "current_stop_name",
            "delay_minutes",
            "delay_reason",
            "route_deviation_noted",
            "notes",
            "status_logs",
            "created_at",
        ]
        read_only_fields = ["id", "school", "trip_code", "actual_start", "actual_end", "created_at"]
        extra_kwargs = {"trip_code": {"required": False}}
