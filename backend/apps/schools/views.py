from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.authorization.permissions import HasPermission, IsSuperAdmin
from apps.schools.models import AcademicYear, School, SchoolSetting, SystemSetting
from apps.schools.serializers import (
    AcademicYearSerializer,
    SchoolSerializer,
    SchoolSettingSerializer,
    SystemSettingSerializer,
)


class SchoolViewSet(viewsets.ModelViewSet):
    serializer_class = SchoolSerializer
    search_fields = ["name", "code", "city", "email"]
    filterset_fields = ["is_active", "city", "state"]
    ordering_fields = ["name", "code", "created_at"]

    def get_queryset(self):
        user = self.request.user
        qs = School.objects.all()
        if user.is_superuser or user.has_role("super_admin"):
            return qs
        if user.school_id:
            return qs.filter(id=user.school_id)
        return qs.none()

    def get_permissions(self):
        if self.action in ("create", "destroy"):
            return [IsAuthenticated(), IsSuperAdmin()]
        return [IsAuthenticated(), HasPermission("schools.view")]

    def perform_destroy(self, instance):
        instance.soft_delete()


class AcademicYearViewSet(viewsets.ModelViewSet):
    serializer_class = AcademicYearSerializer
    filterset_fields = ["school", "is_current", "is_active"]
    search_fields = ["name"]
    ordering_fields = ["start_date", "name"]

    def get_queryset(self):
        user = self.request.user
        qs = AcademicYear.objects.select_related("school")
        if user.is_superuser or user.has_role("super_admin"):
            return qs
        if user.school_id:
            return qs.filter(school_id=user.school_id)
        return qs.none()

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("schools.manage")]
        return [IsAuthenticated(), HasPermission("schools.view")]


class SchoolSettingViewSet(viewsets.ModelViewSet):
    serializer_class = SchoolSettingSerializer
    filterset_fields = ["school", "key", "is_public"]

    def get_queryset(self):
        user = self.request.user
        qs = SchoolSetting.objects.select_related("school")
        if user.is_superuser or user.has_role("super_admin"):
            return qs
        if user.school_id:
            return qs.filter(school_id=user.school_id)
        return qs.none()

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("schools.manage")]
        return [IsAuthenticated(), HasPermission("schools.view")]


class SystemSettingViewSet(viewsets.ModelViewSet):
    serializer_class = SystemSettingSerializer
    queryset = SystemSetting.objects.all()
    permission_classes = [IsAuthenticated, IsSuperAdmin]
    filterset_fields = ["category", "key"]
    search_fields = ["key", "description"]
