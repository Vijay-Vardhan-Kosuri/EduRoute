"""StudentAllocation, AllocationHistory, and TemporaryRouteChange models."""

from django.conf import settings
from django.db import models

from apps.core.models import SchoolScopedModel, TimeStampedModel


class StudentAllocation(SchoolScopedModel):
    student = models.ForeignKey(
        "students.Student", on_delete=models.CASCADE, related_name="allocations"
    )
    route = models.ForeignKey("routes.Route", on_delete=models.CASCADE, related_name="allocations")
    pickup_stop = models.ForeignKey(
        "stops.BusStop",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="pickup_allocations",
    )
    dropoff_stop = models.ForeignKey(
        "stops.BusStop",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="dropoff_allocations",
    )
    seat_number = models.CharField(max_length=16, blank=True)
    effective_from = models.DateField()
    effective_to = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    remarks = models.TextField(blank=True)

    class Meta:
        db_table = "student_allocations"
        ordering = ["-is_active", "-effective_from"]

    def __str__(self) -> str:
        return f"{self.student.admission_number} -> {self.route.code}"


class AllocationHistory(TimeStampedModel):
    student = models.ForeignKey(
        "students.Student", on_delete=models.CASCADE, related_name="allocation_history"
    )
    previous_route = models.ForeignKey(
        "routes.Route",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="history_from",
    )
    new_route = models.ForeignKey(
        "routes.Route",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="history_to",
    )
    action = models.CharField(max_length=40)
    reason = models.TextField(blank=True)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        db_table = "allocation_history"
        ordering = ["-created_at"]


class TemporaryRouteChange(SchoolScopedModel):
    student = models.ForeignKey(
        "students.Student", on_delete=models.CASCADE, related_name="temp_route_changes"
    )
    temporary_route = models.ForeignKey(
        "routes.Route", on_delete=models.CASCADE, related_name="temporary_students"
    )
    temporary_stop = models.ForeignKey(
        "stops.BusStop", on_delete=models.SET_NULL, null=True, blank=True
    )
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField(blank=True)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "temporary_route_changes"
        ordering = ["-start_date"]
