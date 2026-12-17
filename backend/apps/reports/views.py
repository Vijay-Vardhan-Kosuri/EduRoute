import csv
from datetime import timedelta

from django.db.models import Count, Sum
from django.http import HttpResponse
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.allocations.models import StudentAllocation
from apps.attendance.models import AttendanceRecord
from apps.authorization.permissions import HasPermission
from apps.authorization.services import AuthorizationService
from apps.finance.models import Invoice, Payment
from apps.incidents.models import Incident
from apps.maintenance.models import MaintenanceRecord
from apps.routes.models import Route
from apps.schools.models import School
from apps.staff.models import DriverProfile
from apps.students.models import Student
from apps.trips.models import Trip
from apps.vehicles.models import Vehicle


def _scope_school(qs, user):
    if user.is_superuser or user.has_role("super_admin"):
        return qs
    if user.school_id:
        return qs.filter(school_id=user.school_id)
    return qs.none()


class DashboardAnalyticsView(APIView):
    """Returns real database-backed dashboard metrics tailored to the authenticated user's role."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        today = timezone.now().date()
        is_super = user.is_superuser or user.has_role("super_admin")

        if user.has_role("parent") and not (is_super or user.has_role("school_admin")):
            child_ids = AuthorizationService.get_parent_student_ids(user)
            children = Student.objects.filter(id__in=child_ids).prefetch_related(
                "allocations__route__assigned_vehicle",
                "allocations__pickup_stop",
            )
            child_data = []
            for child in children:
                alloc = child.allocations.filter(is_active=True, is_deleted=False).first()
                last_att = (
                    AttendanceRecord.objects.filter(student=child).order_by("-recorded_at").first()
                )
                pending_fees = Invoice.objects.filter(
                    student=child,
                    status__in=(
                        Invoice.Status.PENDING,
                        Invoice.Status.PARTIAL,
                        Invoice.Status.OVERDUE,
                    ),
                ).aggregate(total=Sum("total_amount"), paid=Sum("paid_amount"))
                due = float((pending_fees["total"] or 0) - (pending_fees["paid"] or 0))
                child_data.append(
                    {
                        "id": str(child.id),
                        "name": child.full_name,
                        "admission_number": child.admission_number,
                        "class_name": child.class_name,
                        "route_code": alloc.route.code if alloc else None,
                        "route_name": alloc.route.name if alloc else None,
                        "vehicle_code": (
                            alloc.route.assigned_vehicle.fleet_code
                            if alloc and alloc.route.assigned_vehicle
                            else None
                        ),
                        "pickup_stop": alloc.pickup_stop.name
                        if alloc and alloc.pickup_stop
                        else None,
                        "last_attendance": last_att.status if last_att else None,
                        "last_attendance_at": last_att.recorded_at.isoformat()
                        if last_att
                        else None,
                        "pending_fee_balance": due,
                    }
                )
            return Response(
                {
                    "role": "parent",
                    "children_count": len(child_data),
                    "children": child_data,
                    "unread_notifications": user.notifications.filter(is_read=False).count(),
                }
            )

        students = _scope_school(Student.objects.all(), user)
        vehicles = _scope_school(Vehicle.objects.all(), user)
        routes = _scope_school(Route.objects.all(), user)
        drivers = _scope_school(DriverProfile.objects.all(), user)
        trips = _scope_school(Trip.objects.all(), user)
        attendance = _scope_school(AttendanceRecord.objects.filter(trip__service_date=today), user)
        invoices = _scope_school(Invoice.objects.all(), user)
        incidents = _scope_school(Incident.objects.exclude(status=Incident.Status.CLOSED), user)
        maintenance = _scope_school(
            MaintenanceRecord.objects.filter(
                status__in=(
                    MaintenanceRecord.Status.SCHEDULED,
                    MaintenanceRecord.Status.IN_PROGRESS,
                )
            ),
            user,
        )

        fee_agg = invoices.aggregate(
            total_billed=Sum("total_amount"),
            total_collected=Sum("paid_amount"),
        )
        billed = float(fee_agg["total_billed"] or 0)
        collected = float(fee_agg["total_collected"] or 0)

        route_util = [
            {
                "route_code": r.code,
                "route_name": r.name,
                "occupied": r.occupied_seats,
                "capacity": r.seat_capacity,
                "utilization_pct": round((r.occupied_seats / r.seat_capacity) * 100, 1)
                if r.seat_capacity > 0
                else 0,
            }
            for r in routes.select_related("assigned_vehicle")[:10]
        ]

        vehicle_status_breakdown = list(
            vehicles.values("status").annotate(count=Count("id")).order_by("status")
        )

        # Last 7 days attendance trend
        trend = []
        for i in range(6, -1, -1):
            d = today - timedelta(days=i)
            day_qs = _scope_school(AttendanceRecord.objects.filter(trip__service_date=d), user)
            trend.append(
                {
                    "date": d.strftime("%b %d"),
                    "boarded": day_qs.filter(status=AttendanceRecord.Status.BOARDED).count(),
                    "dropped_off": day_qs.filter(
                        status=AttendanceRecord.Status.DROPPED_OFF
                    ).count(),
                    "absent": day_qs.filter(status=AttendanceRecord.Status.ABSENT).count(),
                }
            )

        payload = {
            "role": "super_admin"
            if is_super
            else (user.get_role_codes()[0] if user.get_role_codes() else "user"),
            "summary": {
                "total_schools": School.objects.count() if is_super else 1,
                "total_users": User.objects.count()
                if is_super
                else User.objects.filter(school_id=user.school_id).count(),
                "total_students": students.count(),
                "enrolled_students": students.filter(
                    transport_status=Student.TransportStatus.ENROLLED
                ).count(),
                "total_vehicles": vehicles.count(),
                "available_vehicles": vehicles.filter(status=Vehicle.Status.AVAILABLE).count(),
                "active_vehicles": vehicles.filter(status=Vehicle.Status.ON_TRIP).count(),
                "maintenance_vehicles": vehicles.filter(
                    status=Vehicle.Status.UNDER_MAINTENANCE
                ).count(),
                "gps_vehicles": vehicles.filter(has_gps=True).count(),
                "total_routes": routes.count(),
                "active_routes": routes.filter(is_active=True).count(),
                "active_drivers": drivers.filter(employment_status="active").count(),
                "active_trips": trips.filter(
                    status__in=(Trip.Status.IN_PROGRESS, Trip.Status.DELAYED)
                ).count(),
                "delayed_trips": trips.filter(status=Trip.Status.DELAYED).count(),
                "students_boarded_today": attendance.filter(
                    status=AttendanceRecord.Status.BOARDED
                ).count(),
                "students_dropped_today": attendance.filter(
                    status=AttendanceRecord.Status.DROPPED_OFF
                ).count(),
                "open_incidents": incidents.count(),
                "maintenance_alerts": maintenance.count(),
                "total_billed_fees": billed,
                "total_collected_fees": collected,
                "pending_fees": max(0.0, billed - collected),
            },
            "route_utilization": route_util,
            "vehicle_status_breakdown": vehicle_status_breakdown,
            "attendance_trend": trend,
        }
        return Response(payload)


class RouteUtilizationReportView(APIView):
    permission_classes = [IsAuthenticated, HasPermission("reports.view")]

    def get(self, request):
        routes = _scope_school(
            Route.objects.select_related("assigned_vehicle", "assigned_driver__user"),
            request.user,
        )
        rows = [
            {
                "route_code": r.code,
                "route_name": r.name,
                "vehicle": r.assigned_vehicle.fleet_code if r.assigned_vehicle else "Unassigned",
                "driver": r.assigned_driver.user.full_name if r.assigned_driver else "Unassigned",
                "capacity": r.seat_capacity,
                "occupied": r.occupied_seats,
                "available": r.available_seats,
                "utilization_pct": round((r.occupied_seats / r.seat_capacity) * 100, 1)
                if r.seat_capacity > 0
                else 0,
                "distance_km": float(r.distance_km),
                "is_active": r.is_active,
            }
            for r in routes
        ]
        if (
            request.query_params.get("export") == "csv"
            or request.query_params.get("format") == "csv"
        ):
            response = HttpResponse(content_type="text/csv")
            response["Content-Disposition"] = 'attachment; filename="route_utilization_report.csv"'
            writer = csv.DictWriter(response, fieldnames=rows[0].keys() if rows else ["route_code"])
            writer.writeheader()
            writer.writerows(rows)
            return response
        return Response({"count": len(rows), "results": rows})


class FinanceSummaryReportView(APIView):
    permission_classes = [IsAuthenticated, HasPermission("finance.export")]

    def get(self, request):
        invoices = _scope_school(Invoice.objects.select_related("student"), request.user)
        payments = _scope_school(Payment.objects.select_related("invoice__student"), request.user)
        agg = invoices.aggregate(
            billed=Sum("total_amount"),
            collected=Sum("paid_amount"),
            discounts=Sum("discount_amount"),
            late_fees=Sum("late_fee_amount"),
        )
        by_status = list(
            invoices.values("status").annotate(count=Count("id"), total=Sum("total_amount"))
        )
        return Response(
            {
                "summary": {
                    "total_invoices": invoices.count(),
                    "total_payments": payments.count(),
                    "total_billed": float(agg["billed"] or 0),
                    "total_collected": float(agg["collected"] or 0),
                    "total_outstanding": float((agg["billed"] or 0) - (agg["collected"] or 0)),
                    "total_discounts": float(agg["discounts"] or 0),
                    "total_late_fees": float(agg["late_fees"] or 0),
                },
                "by_status": by_status,
            }
        )


class AllocationExportReportView(APIView):
    permission_classes = [IsAuthenticated, HasPermission("reports.export")]

    def get(self, request):
        allocs = _scope_school(
            StudentAllocation.objects.select_related("student", "route", "pickup_stop").filter(
                is_active=True
            ),
            request.user,
        )
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="student_allocations.csv"'
        writer = csv.writer(response)
        writer.writerow(
            [
                "Admission No",
                "Student Name",
                "Class",
                "Route Code",
                "Route Name",
                "Pickup Stop",
                "Seat",
                "Effective From",
            ]
        )
        for a in allocs:
            writer.writerow(
                [
                    a.student.admission_number,
                    a.student.full_name,
                    a.student.class_name,
                    a.route.code,
                    a.route.name,
                    a.pickup_stop.name if a.pickup_stop else "",
                    a.seat_number,
                    a.effective_from.isoformat(),
                ]
            )
        return response
