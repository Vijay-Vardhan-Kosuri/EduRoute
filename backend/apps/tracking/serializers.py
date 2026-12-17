from rest_framework import serializers

from apps.tracking.models import GPSDevice, GPSLocation


class GPSDeviceSerializer(serializers.ModelSerializer):
    vehicle_code = serializers.CharField(source="vehicle.fleet_code", read_only=True, default=None)

    class Meta:
        model = GPSDevice
        fields = [
            "id",
            "school",
            "device_id",
            "vehicle",
            "vehicle_code",
            "provider",
            "is_simulated",
            "is_active",
            "last_heartbeat_at",
        ]
        extra_kwargs = {"school": {"required": False}}


class GPSLocationSerializer(serializers.ModelSerializer):
    vehicle_code = serializers.CharField(source="vehicle.fleet_code", read_only=True)
    vehicle_reg = serializers.CharField(source="vehicle.registration_number", read_only=True)
    trip_code = serializers.CharField(source="trip.trip_code", read_only=True, default=None)
    route_name = serializers.CharField(source="trip.route.name", read_only=True, default=None)
    is_stale = serializers.ReadOnlyField()

    class Meta:
        model = GPSLocation
        fields = [
            "id",
            "vehicle",
            "vehicle_code",
            "vehicle_reg",
            "trip",
            "trip_code",
            "route_name",
            "latitude",
            "longitude",
            "speed_kmh",
            "heading",
            "accuracy_meters",
            "source",
            "is_simulated",
            "is_stale",
            "recorded_at",
        ]
        read_only_fields = ["id", "is_stale", "recorded_at"]


class GPSIngestSerializer(serializers.Serializer):
    vehicle = serializers.UUIDField()
    trip = serializers.UUIDField(required=False, allow_null=True)
    latitude = serializers.DecimalField(max_digits=9, decimal_places=6, min_value=-90, max_value=90)
    longitude = serializers.DecimalField(
        max_digits=9, decimal_places=6, min_value=-180, max_value=180
    )
    speed_kmh = serializers.DecimalField(
        max_digits=6, decimal_places=2, required=False, default=0, min_value=0
    )
    heading = serializers.DecimalField(
        max_digits=6, decimal_places=2, required=False, default=0, min_value=0, max_value=360
    )
    source = serializers.CharField(required=False, default="simulated")
    is_simulated = serializers.BooleanField(required=False, default=True)
