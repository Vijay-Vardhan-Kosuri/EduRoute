from datetime import timedelta

from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasPermission, SchoolIsolationMixin
from apps.staff.models import (
    AttendantProfile,
    DriverPerformanceRecord,
    DriverProfile,
    StaffAttendance,
)
from apps.staff.serializers import (
    AttendantProfileSerializer,
    DriverPerformanceSerializer,
    DriverProfileSerializer,
    StaffAttendanceSerializer,
)


class DriverProfileViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = DriverProfileSerializer
    search_fields = ["user__first_name", "user__last_name", "license_number", "employee_id"]
    filterset_fields = ["school", "employment_status", "is_available"]
    ordering_fields = ["license_expiry", "experience_years", "rating"]

    def get_queryset(self):
        user = self.request.user
        qs = DriverProfile.objects.select_related("user", "school")
        if (
            user.has_role("driver")
            and not user.has_perm_code("staff.manage")
            and not user.is_superuser
        ):
            return qs.filter(user=user)
        return self.get_school_scoped_queryset(qs)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("staff.manage")]
        return [IsAuthenticated(), HasPermission("staff.view")]

    def perform_create(self, serializer):
        self.assign_school_on_create(serializer)

    @action(detail=False, methods=["get"], url_path="expiring-licenses")
    def expiring_licenses(self, request):
        days = int(request.query_params.get("days", 30))
        cutoff = timezone.now().date() + timedelta(days=days)
        qs = self.get_queryset().filter(license_expiry__lte=cutoff)
        return Response(DriverProfileSerializer(qs, many=True).data)


class AttendantProfileViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = AttendantProfileSerializer
    search_fields = ["user__first_name", "user__last_name", "employee_id"]
    filterset_fields = ["school", "employment_status", "is_available", "first_aid_certified"]

    def get_queryset(self):
        qs = AttendantProfile.objects.select_related("user", "school")
        return self.get_school_scoped_queryset(qs)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("staff.manage")]
        return [IsAuthenticated(), HasPermission("staff.view")]

    def perform_create(self, serializer):
        self.assign_school_on_create(serializer)


class StaffAttendanceViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = StaffAttendanceSerializer
    filterset_fields = ["school", "user", "attendance_date", "status"]

    def get_queryset(self):
        qs = StaffAttendance.objects.select_related("user")
        return self.get_school_scoped_queryset(qs)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("staff.manage")]
        return [IsAuthenticated(), HasPermission("staff.view")]

    def perform_create(self, serializer):
        self.assign_school_on_create(serializer)


class DriverPerformanceViewSet(viewsets.ModelViewSet):
    serializer_class = DriverPerformanceSerializer
    filterset_fields = ["driver", "period_label"]

    def get_queryset(self):
        user = self.request.user
        qs = DriverPerformanceRecord.objects.select_related("driver__user")
        if user.is_superuser or user.has_role("super_admin"):
            return qs
        if user.school_id:
            return qs.filter(driver__school_id=user.school_id)
        return qs.none()

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("staff.manage")]
        return [IsAuthenticated(), HasPermission("staff.view")]
