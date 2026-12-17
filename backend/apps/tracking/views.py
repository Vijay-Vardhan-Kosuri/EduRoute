from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.authorization.permissions import HasPermission, SchoolIsolationMixin
from apps.authorization.services import AuthorizationService
from apps.tracking.models import GPSDevice, GPSLocation
from apps.tracking.serializers import (
    GPSDeviceSerializer,
    GPSIngestSerializer,
    GPSLocationSerializer,
)
from apps.tracking.services import TrackingService
from apps.trips.models import Trip
from apps.vehicles.models import Vehicle


class GPSDeviceViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = GPSDeviceSerializer
    filterset_fields = ["school", "provider", "is_simulated", "is_active"]

    def get_queryset(self):
        return self.get_school_scoped_queryset(GPSDevice.objects.select_related("vehicle"))

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("vehicles.manage")]
        return [IsAuthenticated(), HasPermission("tracking.view")]

    def perform_create(self, serializer):
        self.assign_school_on_create(serializer)


class GPSIngestView(APIView):
    permission_classes = [IsAuthenticated, HasPermission("tracking.ingest")]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "gps_ingest"

    def post(self, request):
        serializer = GPSIngestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        vehicle = Vehicle.objects.filter(pk=serializer.validated_data["vehicle"]).first()
        if not vehicle:
            return Response({"detail": "Vehicle not found."}, status=status.HTTP_404_NOT_FOUND)
        trip = None
        if serializer.validated_data.get("trip"):
            trip = Trip.objects.filter(pk=serializer.validated_data["trip"]).first()

        location = TrackingService.ingest_location(
            vehicle=vehicle,
            trip=trip,
            latitude=serializer.validated_data["latitude"],
            longitude=serializer.validated_data["longitude"],
            speed_kmh=serializer.validated_data["speed_kmh"],
            heading=serializer.validated_data["heading"],
            source=serializer.validated_data["source"],
            is_simulated=serializer.validated_data["is_simulated"],
        )
        return Response(GPSLocationSerializer(location).data, status=status.HTTP_201_CREATED)


class LiveFleetTrackingView(APIView):
    permission_classes = [IsAuthenticated, HasPermission("tracking.view")]

    def get(self, request):
        user = request.user
        vehicles = Vehicle.objects.select_related("school")
        if not (user.is_superuser or user.has_role("super_admin")):
            if user.has_role("parent") and not user.has_role("school_admin"):
                child_ids = AuthorizationService.get_parent_student_ids(user)
                vehicles = vehicles.filter(
                    assigned_routes__allocations__student_id__in=child_ids,
                    assigned_routes__allocations__is_active=True,
                ).distinct()
            elif user.school_id:
                vehicles = vehicles.filter(school_id=user.school_id)
            else:
                vehicles = vehicles.none()

        results = []
        for v in vehicles:
            latest = (
                GPSLocation.objects.select_related("trip__route")
                .filter(vehicle=v)
                .order_by("-recorded_at")
                .first()
            )
            active_trip = (
                Trip.objects.select_related("route", "driver__user")
                .filter(
                    vehicle=v,
                    status__in=(Trip.Status.IN_PROGRESS, Trip.Status.DELAYED, Trip.Status.PAUSED),
                )
                .first()
            )
            results.append(
                {
                    "vehicle_id": str(v.id),
                    "fleet_code": v.fleet_code,
                    "registration_number": v.registration_number,
                    "status": v.status,
                    "has_gps": v.has_gps,
                    "active_trip": (
                        {
                            "id": str(active_trip.id),
                            "trip_code": active_trip.trip_code,
                            "route_code": active_trip.route.code,
                            "route_name": active_trip.route.name,
                            "driver_name": active_trip.driver.user.full_name,
                            "status": active_trip.status,
                            "delay_minutes": active_trip.delay_minutes,
                        }
                        if active_trip
                        else None
                    ),
                    "location": GPSLocationSerializer(latest).data if latest else None,
                    "tracking_status": (
                        "unavailable" if not latest else ("stale" if latest.is_stale else "live")
                    ),
                }
            )
        return Response(
            {
                "stale_threshold_seconds": TrackingService.get_stale_threshold(),
                "count": len(results),
                "vehicles": results,
            }
        )


class GPSHistoryView(viewsets.ReadOnlyModelViewSet):
    serializer_class = GPSLocationSerializer
    permission_classes = [IsAuthenticated, HasPermission("tracking.view")]
    filterset_fields = ["vehicle", "trip", "is_simulated"]

    def get_queryset(self):
        user = self.request.user
        qs = GPSLocation.objects.select_related("vehicle", "trip__route")
        if user.is_superuser or user.has_role("super_admin"):
            return qs
        if user.school_id:
            return qs.filter(vehicle__school_id=user.school_id)
        return qs.none()


class GPSSimulateStepView(APIView):
    permission_classes = [IsAuthenticated, HasPermission("tracking.simulate")]

    def post(self, request):
        trip_id = request.data.get("trip")
        qs = Trip.objects.select_related("vehicle", "route").filter(
            status__in=(Trip.Status.IN_PROGRESS, Trip.Status.DELAYED)
        )
        if trip_id:
            qs = qs.filter(id=trip_id)
        elif not (request.user.is_superuser or request.user.has_role("super_admin")):
            qs = qs.filter(school_id=request.user.school_id)

        updated = []
        for trip in qs:
            loc = TrackingService.simulate_step_for_trip(trip)
            if loc:
                updated.append(GPSLocationSerializer(loc).data)
        return Response(
            {"simulated_count": len(updated), "is_simulated": True, "locations": updated}
        )
