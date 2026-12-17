"""Trip lifecycle service preventing conflicting assignments and invalid transitions."""

from django.db import transaction
from django.utils import timezone

from apps.core.exceptions import ConflictError, DomainError, ResourceUnavailableError
from apps.trips.models import Trip, TripAssignment, TripStatusLog
from apps.vehicles.models import Vehicle

ALLOWED_TRANSITIONS = {
    Trip.Status.SCHEDULED: {Trip.Status.READY, Trip.Status.IN_PROGRESS, Trip.Status.CANCELLED},
    Trip.Status.READY: {Trip.Status.IN_PROGRESS, Trip.Status.DELAYED, Trip.Status.CANCELLED},
    Trip.Status.IN_PROGRESS: {Trip.Status.PAUSED, Trip.Status.DELAYED, Trip.Status.COMPLETED},
    Trip.Status.DELAYED: {
        Trip.Status.IN_PROGRESS,
        Trip.Status.PAUSED,
        Trip.Status.COMPLETED,
        Trip.Status.CANCELLED,
    },
    Trip.Status.PAUSED: {Trip.Status.IN_PROGRESS, Trip.Status.DELAYED, Trip.Status.CANCELLED},
    Trip.Status.COMPLETED: set(),
    Trip.Status.CANCELLED: set(),
}

ACTIVE_TRIP_STATUSES = (Trip.Status.IN_PROGRESS, Trip.Status.PAUSED, Trip.Status.DELAYED)


class TripService:
    @staticmethod
    @transaction.atomic
    def create_trip(
        *,
        route,
        vehicle,
        driver,
        attendant=None,
        service_date,
        direction,
        scheduled_start,
        scheduled_end=None,
        trip_code=None,
        assigned_by=None,
        notes="",
    ) -> Trip:
        if not vehicle.is_operational:
            raise ResourceUnavailableError(
                f"Vehicle {vehicle.fleet_code} is '{vehicle.status}' and cannot be scheduled for a trip."
            )
        if not driver.is_license_valid:
            raise DomainError(f"Driver {driver.user.full_name}'s license has expired.")
        if driver.employment_status != "active":
            raise DomainError(f"Driver {driver.user.full_name} is not active.")

        if Trip.objects.filter(
            driver=driver, status__in=ACTIVE_TRIP_STATUSES, is_deleted=False
        ).exists():
            raise ConflictError(
                f"Driver {driver.user.full_name} is already operating an active trip."
            )

        if Trip.objects.filter(
            vehicle=vehicle, status__in=ACTIVE_TRIP_STATUSES, is_deleted=False
        ).exists():
            raise ConflictError(
                f"Vehicle {vehicle.fleet_code} is already assigned to an active trip."
            )

        if not trip_code:
            suffix = timezone.now().strftime("%H%M%S")
            trip_code = f"TRP-{route.code}-{service_date.strftime('%Y%m%d')}-{suffix}"

        trip = Trip.objects.create(
            school=route.school,
            trip_code=trip_code,
            route=route,
            vehicle=vehicle,
            driver=driver,
            attendant=attendant,
            service_date=service_date,
            direction=direction,
            scheduled_start=scheduled_start,
            scheduled_end=scheduled_end,
            status=Trip.Status.SCHEDULED,
            notes=notes,
        )
        TripAssignment.objects.create(
            trip=trip,
            vehicle=vehicle,
            driver=driver,
            attendant=attendant,
            assigned_by=assigned_by,
        )
        TripStatusLog.objects.create(
            trip=trip, from_status="", to_status=Trip.Status.SCHEDULED, changed_by=assigned_by
        )
        return trip

    @staticmethod
    @transaction.atomic
    def transition_status(
        *, trip: Trip, new_status: str, actor=None, remarks="", delay_minutes=None
    ) -> Trip:
        allowed = ALLOWED_TRANSITIONS.get(trip.status, set())
        if new_status not in allowed:
            raise DomainError(f"Cannot transition trip from '{trip.status}' to '{new_status}'.")

        old_status = trip.status
        if new_status == Trip.Status.IN_PROGRESS and old_status in (
            Trip.Status.SCHEDULED,
            Trip.Status.READY,
        ):
            other_driver_active = (
                Trip.objects.filter(driver=trip.driver, status__in=ACTIVE_TRIP_STATUSES)
                .exclude(id=trip.id)
                .exists()
            )
            if other_driver_active:
                raise ConflictError("Driver already has another trip in progress.")
            other_vehicle_active = (
                Trip.objects.filter(vehicle=trip.vehicle, status__in=ACTIVE_TRIP_STATUSES)
                .exclude(id=trip.id)
                .exists()
            )
            if other_vehicle_active:
                raise ConflictError("Vehicle is already on another trip in progress.")
            trip.actual_start = timezone.now()
            trip.vehicle.status = Vehicle.Status.ON_TRIP
            trip.vehicle.save(update_fields=["status", "updated_at"])

        if new_status == Trip.Status.COMPLETED:
            trip.actual_end = timezone.now()
            if trip.vehicle.status == Vehicle.Status.ON_TRIP:
                trip.vehicle.status = Vehicle.Status.AVAILABLE
                trip.vehicle.save(update_fields=["status", "updated_at"])

        if new_status == Trip.Status.CANCELLED and trip.vehicle.status == Vehicle.Status.ON_TRIP:
            trip.vehicle.status = Vehicle.Status.AVAILABLE
            trip.vehicle.save(update_fields=["status", "updated_at"])

        if delay_minutes is not None:
            trip.delay_minutes = int(delay_minutes)
            if remarks:
                trip.delay_reason = remarks

        trip.status = new_status
        trip.save()
        TripStatusLog.objects.create(
            trip=trip,
            from_status=old_status,
            to_status=new_status,
            changed_by=actor,
            remarks=remarks,
        )
        return trip
