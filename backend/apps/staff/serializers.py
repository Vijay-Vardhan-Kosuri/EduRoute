from rest_framework import serializers

from apps.staff.models import (
    AttendantProfile,
    DriverPerformanceRecord,
    DriverProfile,
    StaffAttendance,
)


class DriverProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.full_name", read_only=True)
    email = serializers.CharField(source="user.email", read_only=True)
    phone = serializers.CharField(source="user.phone", read_only=True)
    is_license_valid = serializers.ReadOnlyField()
    can_take_trip = serializers.ReadOnlyField()

    class Meta:
        model = DriverProfile
        fields = [
            "id",
            "school",
            "user",
            "full_name",
            "email",
            "phone",
            "employee_id",
            "license_number",
            "license_category",
            "license_expiry",
            "is_license_valid",
            "can_take_trip",
            "experience_years",
            "address",
            "emergency_contact_name",
            "emergency_contact_phone",
            "employment_status",
            "is_available",
            "rating",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
        extra_kwargs = {"school": {"required": False}}


class AttendantProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.full_name", read_only=True)
    email = serializers.CharField(source="user.email", read_only=True)
    phone = serializers.CharField(source="user.phone", read_only=True)

    class Meta:
        model = AttendantProfile
        fields = [
            "id",
            "school",
            "user",
            "full_name",
            "email",
            "phone",
            "employee_id",
            "address",
            "emergency_contact_name",
            "emergency_contact_phone",
            "first_aid_certified",
            "employment_status",
            "is_available",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
        extra_kwargs = {"school": {"required": False}}


class StaffAttendanceSerializer(serializers.ModelSerializer):
    staff_name = serializers.CharField(source="user.full_name", read_only=True)

    class Meta:
        model = StaffAttendance
        fields = [
            "id",
            "school",
            "user",
            "staff_name",
            "attendance_date",
            "status",
            "check_in_time",
            "check_out_time",
            "notes",
        ]
        extra_kwargs = {"school": {"required": False}}


class DriverPerformanceSerializer(serializers.ModelSerializer):
    driver_name = serializers.CharField(source="driver.user.full_name", read_only=True)

    class Meta:
        model = DriverPerformanceRecord
        fields = [
            "id",
            "driver",
            "driver_name",
            "period_label",
            "on_time_rate",
            "trips_completed",
            "incidents_count",
            "score",
            "remarks",
            "created_at",
        ]
