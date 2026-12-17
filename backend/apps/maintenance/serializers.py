from rest_framework import serializers

from apps.maintenance.models import MaintenanceRecord, VehicleInspection


class MaintenanceRecordSerializer(serializers.ModelSerializer):
    vehicle_code = serializers.CharField(source="vehicle.fleet_code", read_only=True)
    vehicle_reg = serializers.CharField(source="vehicle.registration_number", read_only=True)

    class Meta:
        model = MaintenanceRecord
        fields = [
            "id",
            "school",
            "vehicle",
            "vehicle_code",
            "vehicle_reg",
            "maintenance_type",
            "title",
            "description",
            "scheduled_date",
            "completed_date",
            "vendor",
            "parts_replaced",
            "cost",
            "odometer_km",
            "next_service_due",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "school", "created_at"]


class VehicleInspectionSerializer(serializers.ModelSerializer):
    vehicle_code = serializers.CharField(source="vehicle.fleet_code", read_only=True)

    class Meta:
        model = VehicleInspection
        fields = [
            "id",
            "vehicle",
            "vehicle_code",
            "inspection_date",
            "passed",
            "brakes_ok",
            "tires_ok",
            "lights_ok",
            "first_aid_ok",
            "fire_extinguisher_ok",
            "remarks",
            "created_at",
        ]
