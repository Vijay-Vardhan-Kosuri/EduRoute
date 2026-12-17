"""Allocation business logic enforcing route capacity and single active allocation."""

from django.db import transaction

from apps.allocations.models import AllocationHistory, StudentAllocation
from apps.core.exceptions import CapacityExceededError, ConflictError, DomainError
from apps.students.models import Student


class AllocationService:
    @staticmethod
    @transaction.atomic
    def allocate_student(
        *,
        student,
        route,
        pickup_stop=None,
        dropoff_stop=None,
        effective_from,
        seat_number="",
        remarks="",
        assigned_by=None,
    ) -> StudentAllocation:
        if not student.transport_eligible:
            raise DomainError("This student is not marked eligible for school transport.")

        if not route.is_active:
            raise DomainError(f"Route {route.code} is not active.")

        if student.school_id != route.school_id:
            raise DomainError("Student and route must belong to the same school.")

        if route.assigned_vehicle and route.occupied_seats >= route.seat_capacity:
            raise CapacityExceededError(
                f"Route {route.code} has no available seats "
                f"({route.occupied_seats}/{route.seat_capacity})."
            )

        existing = StudentAllocation.objects.filter(
            student=student, is_active=True, is_deleted=False
        ).first()
        if existing:
            raise ConflictError(
                f"Student {student.admission_number} already has an active allocation on route "
                f"{existing.route.code}. Use reassign instead."
            )

        alloc = StudentAllocation.objects.create(
            school=student.school,
            student=student,
            route=route,
            pickup_stop=pickup_stop,
            dropoff_stop=dropoff_stop or pickup_stop,
            seat_number=seat_number,
            effective_from=effective_from,
            is_active=True,
            assigned_by=assigned_by,
            remarks=remarks,
        )
        student.transport_status = Student.TransportStatus.ENROLLED
        student.save(update_fields=["transport_status", "updated_at"])

        AllocationHistory.objects.create(
            student=student,
            new_route=route,
            action="allocated",
            reason=remarks,
            changed_by=assigned_by,
        )
        return alloc

    @staticmethod
    @transaction.atomic
    def reassign_student(
        *, allocation: StudentAllocation, new_route, new_stop=None, reason="", changed_by=None
    ):
        if new_route.id != allocation.route_id:
            if new_route.assigned_vehicle and new_route.occupied_seats >= new_route.seat_capacity:
                raise CapacityExceededError(f"Target route {new_route.code} is at full capacity.")

        old_route = allocation.route
        allocation.route = new_route
        if new_stop is not None:
            allocation.pickup_stop = new_stop
            allocation.dropoff_stop = new_stop
        allocation.remarks = reason or allocation.remarks
        allocation.save()

        AllocationHistory.objects.create(
            student=allocation.student,
            previous_route=old_route,
            new_route=new_route,
            action="reassigned",
            reason=reason,
            changed_by=changed_by,
        )
        return allocation
