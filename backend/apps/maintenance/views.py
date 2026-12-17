from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasPermission, SchoolIsolationMixin
from apps.maintenance.models import MaintenanceRecord, VehicleInspection
from apps.maintenance.serializers import (
    MaintenanceRecordSerializer,
    VehicleInspectionSerializer,
)
from apps.vehicles.models import Vehicle


class MaintenanceRecordViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = MaintenanceRecordSerializer
    filterset_fields = ["school", "vehicle", "maintenance_type", "status"]
    search_fields = ["title", "vendor", "vehicle__fleet_code", "vehicle__registration_number"]
    ordering_fields = ["scheduled_date", "cost", "status"]

    def get_queryset(self):
        return self.get_school_scoped_queryset(MaintenanceRecord.objects.select_related("vehicle"))

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "start", "complete"):
            return [IsAuthenticated(), HasPermission("maintenance.manage")]
        return [IsAuthenticated(), HasPermission("maintenance.view")]

    def perform_create(self, serializer):
        vehicle = serializer.validated_data["vehicle"]
        record = serializer.save(school=vehicle.school, requested_by=self.request.user)
        if record.status == MaintenanceRecord.Status.IN_PROGRESS:
            vehicle.status = Vehicle.Status.UNDER_MAINTENANCE
            vehicle.save(update_fields=["status", "updated_at"])

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        record = self.get_object()
        record.status = MaintenanceRecord.Status.IN_PROGRESS
        record.save(update_fields=["status", "updated_at"])
        record.vehicle.status = Vehicle.Status.UNDER_MAINTENANCE
        record.vehicle.save(update_fields=["status", "updated_at"])
        return Response(MaintenanceRecordSerializer(record).data)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        record = self.get_object()
        record.status = MaintenanceRecord.Status.COMPLETED
        record.completed_date = timezone.now().date()
        record.save(update_fields=["status", "completed_date", "updated_at"])
        if record.vehicle.status == Vehicle.Status.UNDER_MAINTENANCE:
            record.vehicle.status = Vehicle.Status.AVAILABLE
            record.vehicle.save(update_fields=["status", "updated_at"])
        return Response(MaintenanceRecordSerializer(record).data)


class VehicleInspectionViewSet(viewsets.ModelViewSet):
    serializer_class = VehicleInspectionSerializer
    filterset_fields = ["vehicle", "passed"]

    def get_queryset(self):
        user = self.request.user
        qs = VehicleInspection.objects.select_related("vehicle")
        if user.is_superuser or user.has_role("super_admin"):
            return qs
        if user.school_id:
            return qs.filter(vehicle__school_id=user.school_id)
        return qs.none()

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("maintenance.manage")]
        return [IsAuthenticated(), HasPermission("maintenance.view")]

    def perform_create(self, serializer):
        inspection = serializer.save(inspector=self.request.user)
        if not inspection.passed:
            inspection.vehicle.status = Vehicle.Status.UNDER_MAINTENANCE
            inspection.vehicle.save(update_fields=["status", "updated_at"])
