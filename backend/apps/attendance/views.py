from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.attendance.models import AttendanceRecord
from apps.attendance.serializers import AttendanceRecordSerializer
from apps.authorization.permissions import HasPermission, SchoolIsolationMixin
from apps.authorization.services import AuthorizationService
from apps.notifications.services import NotificationService
from apps.students.models import Student
from apps.trips.models import Trip


class AttendanceRecordViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = AttendanceRecordSerializer
    filterset_fields = ["school", "trip", "student", "route", "status"]
    search_fields = [
        "student__first_name",
        "student__last_name",
        "student__admission_number",
        "trip__trip_code",
    ]

    def get_queryset(self):
        user = self.request.user
        qs = AttendanceRecord.objects.select_related(
            "student", "trip", "route", "bus_stop", "recorded_by"
        )
        if user.has_role("parent") and not user.has_role("school_admin") and not user.is_superuser:
            return qs.filter(student_id__in=AuthorizationService.get_parent_student_ids(user))
        if user.has_role("student") and not user.has_role("school_admin") and not user.is_superuser:
            return qs.filter(student__user=user)
        return self.get_school_scoped_queryset(qs)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "mark"):
            return [IsAuthenticated(), HasPermission("attendance.mark")]
        return [IsAuthenticated(), HasPermission("attendance.view")]

    @action(detail=False, methods=["post"])
    def mark(self, request):
        trip_id = request.data.get("trip")
        student_id = request.data.get("student")
        new_status = request.data.get("status")
        notes = request.data.get("notes", "")

        valid = [c[0] for c in AttendanceRecord.Status.choices]
        if new_status not in valid:
            return Response({"detail": f"Invalid status. Allowed: {valid}"}, status=400)

        trip = Trip.objects.select_related("route").filter(pk=trip_id).first()
        student = Student.objects.filter(pk=student_id).first()
        if not trip or not student:
            return Response({"detail": "Valid trip and student are required."}, status=404)

        now = timezone.now()
        record, created = AttendanceRecord.objects.get_or_create(
            trip=trip,
            student=student,
            defaults={
                "school": trip.school,
                "route": trip.route,
                "status": new_status,
                "recorded_by": request.user,
                "recorded_at": now,
                "notes": notes,
            },
        )
        record.status = new_status
        record.recorded_by = request.user
        record.recorded_at = now
        if notes:
            record.notes = notes
        if new_status == AttendanceRecord.Status.BOARDED and not record.boarded_at:
            record.boarded_at = now
        elif new_status == AttendanceRecord.Status.DROPPED_OFF:
            record.dropped_off_at = now
        record.save()

        # Notify linked parents on boarding, drop-off, or missing student
        if new_status in (
            AttendanceRecord.Status.BOARDED,
            AttendanceRecord.Status.DROPPED_OFF,
            AttendanceRecord.Status.NOT_BOARDED,
        ):
            NotificationService.notify_student_parents(
                student=student,
                event_type=f"attendance.{new_status}",
                title=f"Student {new_status.replace('_', ' ').title()}: {student.first_name}",
                message=(
                    f"{student.full_name} was marked '{new_status.replace('_', ' ')}' "
                    f"on route {trip.route.code} (Trip {trip.trip_code})."
                ),
            )

        return Response(
            AttendanceRecordSerializer(record).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )
