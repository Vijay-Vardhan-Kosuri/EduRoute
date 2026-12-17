from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.allocations.models import (
    AllocationHistory,
    StudentAllocation,
    TemporaryRouteChange,
)
from apps.allocations.serializers import (
    AllocationHistorySerializer,
    StudentAllocationSerializer,
    TemporaryRouteChangeSerializer,
)
from apps.allocations.services import AllocationService
from apps.authorization.permissions import HasPermission, SchoolIsolationMixin
from apps.routes.models import Route
from apps.stops.models import BusStop


class StudentAllocationViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = StudentAllocationSerializer
    filterset_fields = ["school", "student", "route", "pickup_stop", "is_active"]
    search_fields = [
        "student__first_name",
        "student__last_name",
        "student__admission_number",
        "route__code",
    ]

    def get_queryset(self):
        qs = StudentAllocation.objects.select_related(
            "student", "route", "pickup_stop", "dropoff_stop"
        )
        return self.get_school_scoped_queryset(qs)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "reassign"):
            return [IsAuthenticated(), HasPermission("allocations.manage")]
        return [IsAuthenticated(), HasPermission("allocations.view")]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        alloc = AllocationService.allocate_student(
            student=serializer.validated_data["student"],
            route=serializer.validated_data["route"],
            pickup_stop=serializer.validated_data.get("pickup_stop"),
            dropoff_stop=serializer.validated_data.get("dropoff_stop"),
            effective_from=serializer.validated_data["effective_from"],
            seat_number=serializer.validated_data.get("seat_number", ""),
            remarks=serializer.validated_data.get("remarks", ""),
            assigned_by=request.user,
        )
        return Response(StudentAllocationSerializer(alloc).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def reassign(self, request, pk=None):
        alloc = self.get_object()
        route_id = request.data.get("route")
        stop_id = request.data.get("pickup_stop")
        reason = request.data.get("reason", "")
        new_route = Route.objects.get(pk=route_id)
        new_stop = BusStop.objects.filter(pk=stop_id).first() if stop_id else None
        updated = AllocationService.reassign_student(
            allocation=alloc,
            new_route=new_route,
            new_stop=new_stop,
            reason=reason,
            changed_by=request.user,
        )
        return Response(StudentAllocationSerializer(updated).data)

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.soft_delete()


class AllocationHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AllocationHistorySerializer
    permission_classes = [IsAuthenticated, HasPermission("allocations.view")]
    filterset_fields = ["student", "action"]

    def get_queryset(self):
        user = self.request.user
        qs = AllocationHistory.objects.select_related("student", "previous_route", "new_route")
        if user.is_superuser or user.has_role("super_admin"):
            return qs
        if user.school_id:
            return qs.filter(student__school_id=user.school_id)
        return qs.none()


class TemporaryRouteChangeViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = TemporaryRouteChangeSerializer
    filterset_fields = ["student", "temporary_route", "is_active"]

    def get_queryset(self):
        qs = TemporaryRouteChange.objects.select_related(
            "student", "temporary_route", "temporary_stop"
        )
        return self.get_school_scoped_queryset(qs)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("allocations.manage")]
        return [IsAuthenticated(), HasPermission("allocations.view")]

    def perform_create(self, serializer):
        student = serializer.validated_data["student"]
        serializer.save(school=student.school, approved_by=self.request.user)
