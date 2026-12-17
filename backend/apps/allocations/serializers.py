from rest_framework import serializers

from apps.allocations.models import (
    AllocationHistory,
    StudentAllocation,
    TemporaryRouteChange,
)


class StudentAllocationSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.full_name", read_only=True)
    admission_number = serializers.CharField(source="student.admission_number", read_only=True)
    class_name = serializers.CharField(source="student.class_name", read_only=True)
    route_code = serializers.CharField(source="route.code", read_only=True)
    route_name = serializers.CharField(source="route.name", read_only=True)
    pickup_stop_name = serializers.CharField(
        source="pickup_stop.name", read_only=True, default=None
    )
    dropoff_stop_name = serializers.CharField(
        source="dropoff_stop.name", read_only=True, default=None
    )

    class Meta:
        model = StudentAllocation
        fields = [
            "id",
            "school",
            "student",
            "student_name",
            "admission_number",
            "class_name",
            "route",
            "route_code",
            "route_name",
            "pickup_stop",
            "pickup_stop_name",
            "dropoff_stop",
            "dropoff_stop_name",
            "seat_number",
            "effective_from",
            "effective_to",
            "is_active",
            "remarks",
            "created_at",
        ]
        read_only_fields = ["id", "school", "created_at"]


class AllocationHistorySerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.full_name", read_only=True)
    previous_route_code = serializers.CharField(
        source="previous_route.code", read_only=True, default=None
    )
    new_route_code = serializers.CharField(source="new_route.code", read_only=True, default=None)

    class Meta:
        model = AllocationHistory
        fields = [
            "id",
            "student",
            "student_name",
            "previous_route_code",
            "new_route_code",
            "action",
            "reason",
            "created_at",
        ]


class TemporaryRouteChangeSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.full_name", read_only=True)
    route_code = serializers.CharField(source="temporary_route.code", read_only=True)

    class Meta:
        model = TemporaryRouteChange
        fields = [
            "id",
            "school",
            "student",
            "student_name",
            "temporary_route",
            "route_code",
            "temporary_stop",
            "start_date",
            "end_date",
            "reason",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "school", "created_at"]
