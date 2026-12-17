from rest_framework import serializers

from apps.vehicles.models import FuelRecord, Vehicle, VehicleDocument


class VehicleDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = VehicleDocument
        fields = [
            "id",
            "vehicle",
            "doc_type",
            "document_number",
            "issued_date",
            "expiry_date",
            "file",
            "remarks",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class FuelRecordSerializer(serializers.ModelSerializer):
    vehicle_code = serializers.CharField(source="vehicle.fleet_code", read_only=True)

    class Meta:
        model = FuelRecord
        fields = [
            "id",
            "vehicle",
            "vehicle_code",
            "filled_date",
            "liters",
            "cost_total",
            "odometer_km",
            "vendor",
            "receipt_number",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class VehicleSerializer(serializers.ModelSerializer):
    is_operational = serializers.ReadOnlyField()
    has_expiring_documents = serializers.ReadOnlyField()
    school_name = serializers.CharField(source="school.name", read_only=True)
    documents = VehicleDocumentSerializer(many=True, read_only=True)

    class Meta:
        model = Vehicle
        fields = [
            "id",
            "school",
            "school_name",
            "registration_number",
            "fleet_code",
            "manufacturer",
            "model",
            "year",
            "category",
            "fuel_type",
            "seating_capacity",
            "odometer_km",
            "gps_device_id",
            "has_gps",
            "insurance_number",
            "insurance_expiry",
            "registration_expiry",
            "fitness_certificate_expiry",
            "pollution_certificate_expiry",
            "status",
            "is_operational",
            "has_expiring_documents",
            "photo",
            "notes",
            "documents",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
        extra_kwargs = {"school": {"required": False}}

    def validate_seating_capacity(self, value):
        if value < 1 or value > 120:
            raise serializers.ValidationError("Seating capacity must be between 1 and 120.")
        return value
