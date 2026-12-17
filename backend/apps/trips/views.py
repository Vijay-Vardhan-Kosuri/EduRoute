from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasPermission, SchoolIsolationMixin
from apps.authorization.services import AuthorizationService
from apps.trips.models import Trip
from apps.trips.serializers import TripSerializer
from apps.trips.services import TripService


class TripViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = TripSerializer
    filterset_fields = [
        "school",
        "route",
        "vehicle",
        "driver",
        "service_date",
        "direction",
        "status",
    ]
    search_fields = ["trip_code", "route__code", "route__name", "vehicle__fleet_code"]
    ordering_fields = ["service_date", "scheduled_start", "status"]

    def get_queryset(self):
        user = self.request.user
        qs = Trip.objects.select_related(
            "route", "vehicle", "driver__user", "attendant__user", "current_stop"
        ).prefetch_related("status_logs__changed_by")
        if (
            user.has_role("driver")
            and not user.has_perm_code("trips.manage")
            and not user.is_superuser
        ):
            return qs.filter(driver__user=user)
        if (
            user.has_role("bus_attendant")
            and not user.has_perm_code("trips.manage")
            and not user.is_superuser
        ):
            return qs.filter(attendant__user=user)
        if user.has_role("parent") and not user.has_role("school_admin") and not user.is_superuser:
            child_ids = AuthorizationService.get_parent_student_ids(user)
            return qs.filter(
                route__allocations__student_id__in=child_ids, route__allocations__is_active=True
            ).distinct()
        return self.get_school_scoped_queryset(qs)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("trips.manage")]
        if self.action in ("start", "pause", "resume", "complete", "cancel", "report_delay"):
            return [IsAuthenticated(), HasPermission("trips.operate")]
        return [IsAuthenticated(), HasPermission("trips.view")]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        trip = TripService.create_trip(
            route=serializer.validated_data["route"],
            vehicle=serializer.validated_data["vehicle"],
            driver=serializer.validated_data["driver"],
            attendant=serializer.validated_data.get("attendant"),
            service_date=serializer.validated_data["service_date"],
            direction=serializer.validated_data["direction"],
            scheduled_start=serializer.validated_data["scheduled_start"],
            scheduled_end=serializer.validated_data.get("scheduled_end"),
            assigned_by=request.user,
            notes=serializer.validated_data.get("notes", ""),
        )
        return Response(TripSerializer(trip).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        trip = TripService.transition_status(
            trip=self.get_object(),
            new_status=Trip.Status.IN_PROGRESS,
            actor=request.user,
            remarks=request.data.get("remarks", "Trip started"),
        )
        return Response(TripSerializer(trip).data)

    @action(detail=True, methods=["post"])
    def pause(self, request, pk=None):
        trip = TripService.transition_status(
            trip=self.get_object(),
            new_status=Trip.Status.PAUSED,
            actor=request.user,
            remarks=request.data.get("remarks", "Trip paused"),
        )
        return Response(TripSerializer(trip).data)

    @action(detail=True, methods=["post"])
    def resume(self, request, pk=None):
        trip = TripService.transition_status(
            trip=self.get_object(),
            new_status=Trip.Status.IN_PROGRESS,
            actor=request.user,
            remarks=request.data.get("remarks", "Trip resumed"),
        )
        return Response(TripSerializer(trip).data)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        trip = TripService.transition_status(
            trip=self.get_object(),
            new_status=Trip.Status.COMPLETED,
            actor=request.user,
            remarks=request.data.get("remarks", "Trip completed"),
        )
        return Response(TripSerializer(trip).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        trip = TripService.transition_status(
            trip=self.get_object(),
            new_status=Trip.Status.CANCELLED,
            actor=request.user,
            remarks=request.data.get("remarks", "Trip cancelled"),
        )
        return Response(TripSerializer(trip).data)

    @action(detail=True, methods=["post"], url_path="report-delay")
    def report_delay(self, request, pk=None):
        trip = TripService.transition_status(
            trip=self.get_object(),
            new_status=Trip.Status.DELAYED,
            actor=request.user,
            remarks=request.data.get("reason", "Traffic delay"),
            delay_minutes=request.data.get("delay_minutes", 10),
        )
        return Response(TripSerializer(trip).data)
