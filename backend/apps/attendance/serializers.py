from rest_framework import serializers

from apps.attendance.models import AttendanceRecord


class AttendanceRecordSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.full_name", read_only=True)
    admission_number = serializers.CharField(source="student.admission_number", read_only=True)
    class_name = serializers.CharField(source="student.class_name", read_only=True)
    trip_code = serializers.CharField(source="trip.trip_code", read_only=True)
    route_code = serializers.CharField(source="route.code", read_only=True)
    stop_name = serializers.CharField(source="bus_stop.name", read_only=True, default=None)
    recorded_by_name = serializers.CharField(
        source="recorded_by.full_name", read_only=True, default=None
    )

    class Meta:
        model = AttendanceRecord
        fields = [
            "id",
            "school",
            "trip",
            "trip_code",
            "student",
            "student_name",
            "admission_number",
            "class_name",
            "route",
            "route_code",
            "bus_stop",
            "stop_name",
            "status",
            "boarded_at",
            "dropped_off_at",
            "recorded_by",
            "recorded_by_name",
            "recorded_at",
            "notes",
            "missing_alert_sent",
        ]
        read_only_fields = ["id", "school", "route", "recorded_by", "recorded_at"]
