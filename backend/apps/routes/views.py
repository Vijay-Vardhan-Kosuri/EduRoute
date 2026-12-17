from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.audit.services import AuditService
from apps.authorization.permissions import HasPermission, SchoolIsolationMixin
from apps.routes.models import Route, RouteStop
from apps.routes.serializers import RouteSerializer, RouteStopSerializer


class RouteViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = RouteSerializer
    search_fields = ["code", "name", "start_point", "end_point"]
    filterset_fields = ["school", "is_active", "assigned_vehicle", "assigned_driver"]
    ordering_fields = ["code", "name", "distance_km", "created_at"]

    def get_queryset(self):
        qs = Route.objects.select_related(
            "school",
            "assigned_vehicle",
            "assigned_driver__user",
            "assigned_attendant__user",
        ).prefetch_related("route_stops__bus_stop")
        return self.get_school_scoped_queryset(qs)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "recalculate"):
            return [IsAuthenticated(), HasPermission("routes.manage")]
        return [IsAuthenticated(), HasPermission("routes.view")]

    def perform_create(self, serializer):
        route = self.assign_school_on_create(serializer)
        AuditService.log(
            actor=self.request.user,
            action="route.created",
            resource_type="route",
            resource_id=str(route.id),
            details={"code": route.code, "name": route.name},
            request=self.request,
        )

    def perform_destroy(self, instance):
        instance.soft_delete()

    @action(detail=True, methods=["post"])
    def recalculate(self, request, pk=None):
        route = self.get_object()
        distance = route.recalculate_distance()
        return Response(
            {
                "distance_km": distance,
                "estimated_duration_minutes": route.estimated_duration_minutes,
            }
        )


class RouteStopViewSet(viewsets.ModelViewSet):
    serializer_class = RouteStopSerializer
    filterset_fields = ["route", "bus_stop"]
    ordering_fields = ["sequence_order"]

    def get_queryset(self):
        user = self.request.user
        qs = RouteStop.objects.select_related("route", "bus_stop")
        if user.is_superuser or user.has_role("super_admin"):
            return qs
        if user.school_id:
            return qs.filter(route__school_id=user.school_id)
        return qs.none()

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("routes.manage")]
        return [IsAuthenticated(), HasPermission("routes.view")]

    def perform_create(self, serializer):
        instance = serializer.save()
        instance.route.recalculate_distance()

    def perform_destroy(self, instance):
        route = instance.route
        super().perform_destroy(instance)
        route.recalculate_distance()
        return Response(status=status.HTTP_204_NO_CONTENT)
