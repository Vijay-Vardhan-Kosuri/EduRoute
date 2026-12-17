from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasPermission, SchoolIsolationMixin
from apps.vehicles.models import FuelRecord, Vehicle, VehicleDocument
from apps.vehicles.serializers import (
    FuelRecordSerializer,
    VehicleDocumentSerializer,
    VehicleSerializer,
)


class VehicleViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = VehicleSerializer
    search_fields = ["registration_number", "fleet_code", "manufacturer", "model", "gps_device_id"]
    filterset_fields = ["school", "status", "category", "fuel_type", "has_gps"]
    ordering_fields = ["fleet_code", "seating_capacity", "status", "insurance_expiry"]

    def get_queryset(self):
        qs = Vehicle.objects.select_related("school").prefetch_related("documents")
        return self.get_school_scoped_queryset(qs)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "set_status"):
            return [IsAuthenticated(), HasPermission("vehicles.manage")]
        return [IsAuthenticated(), HasPermission("vehicles.view")]

    def perform_create(self, serializer):
        self.assign_school_on_create(serializer)

    def perform_destroy(self, instance):
        instance.soft_delete()

    @action(detail=True, methods=["post"], url_path="set-status")
    def set_status(self, request, pk=None):
        vehicle = self.get_object()
        new_status = request.data.get("status")
        valid = [c[0] for c in Vehicle.Status.choices]
        if new_status not in valid:
            return Response({"detail": f"Invalid status. Allowed: {valid}"}, status=400)
        vehicle.status = new_status
        vehicle.save(update_fields=["status", "updated_at"])
        return Response(VehicleSerializer(vehicle).data)

    @action(detail=False, methods=["get"])
    def available(self, request):
        qs = self.get_queryset().filter(status=Vehicle.Status.AVAILABLE)
        return Response(VehicleSerializer(qs, many=True).data)


class VehicleDocumentViewSet(viewsets.ModelViewSet):
    serializer_class = VehicleDocumentSerializer
    filterset_fields = ["vehicle", "doc_type"]

    def get_queryset(self):
        user = self.request.user
        qs = VehicleDocument.objects.select_related("vehicle")
        if user.is_superuser or user.has_role("super_admin"):
            return qs
        if user.school_id:
            return qs.filter(vehicle__school_id=user.school_id)
        return qs.none()

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("vehicles.manage")]
        return [IsAuthenticated(), HasPermission("vehicles.view")]


class FuelRecordViewSet(viewsets.ModelViewSet):
    serializer_class = FuelRecordSerializer
    filterset_fields = ["vehicle", "filled_date"]

    def get_queryset(self):
        user = self.request.user
        qs = FuelRecord.objects.select_related("vehicle")
        if user.is_superuser or user.has_role("super_admin"):
            return qs
        if user.school_id:
            return qs.filter(vehicle__school_id=user.school_id)
        return qs.none()

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("vehicles.manage")]
        return [IsAuthenticated(), HasPermission("vehicles.view")]
