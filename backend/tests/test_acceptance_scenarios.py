"""End-to-end acceptance workflow tests across EduRoute modules."""

from datetime import date, timedelta

import pytest
from django.utils import timezone

from apps.finance.models import Invoice
from apps.notifications.models import Notification
from apps.students.models import Student
from apps.vehicles.models import Vehicle


@pytest.mark.django_db
def test_scenario_allocation_capacity_and_duplicate_prevention(
    auth_as, school_admin, route, stop, student1, student2, school
):
    client = auth_as(school_admin)
    today = date.today().isoformat()

    # Allocate student 1 (seat 1/2)
    r1 = client.post(
        "/api/v1/allocations/",
        {
            "student": str(student1.id),
            "route": str(route.id),
            "pickup_stop": str(stop.id),
            "effective_from": today,
        },
    )
    assert r1.status_code == 201

    # Duplicate active allocation rejected
    dup = client.post(
        "/api/v1/allocations/",
        {"student": str(student1.id), "route": str(route.id), "effective_from": today},
    )
    assert dup.status_code == 409

    # Allocate student 2 (seat 2/2)
    r2 = client.post(
        "/api/v1/allocations/",
        {
            "student": str(student2.id),
            "route": str(route.id),
            "pickup_stop": str(stop.id),
            "effective_from": today,
        },
    )
    assert r2.status_code == 201

    # Student 3 exceeds capacity (vehicle has 2 seats)
    student3 = Student.objects.create(
        school=school,
        admission_number="ADM-003",
        first_name="Cara",
        last_name="Three",
        class_name="Grade 4",
    )
    overflow = client.post(
        "/api/v1/allocations/",
        {"student": str(student3.id), "route": str(route.id), "effective_from": today},
    )
    assert overflow.status_code == 400


@pytest.mark.django_db
def test_scenario_trip_lifecycle_gps_and_maintenance_lock(
    auth_as, manager, route, vehicle, driver, attendant
):
    client = auth_as(manager)
    trip_res = client.post(
        "/api/v1/trips/",
        {
            "route": str(route.id),
            "vehicle": str(vehicle.id),
            "driver": str(driver.id),
            "attendant": str(attendant.id),
            "service_date": date.today().isoformat(),
            "direction": "morning_pickup",
            "scheduled_start": timezone.now().isoformat(),
        },
    )
    assert trip_res.status_code == 201
    trip_id = trip_res.data["id"]

    # Start trip
    started = client.post(f"/api/v1/trips/{trip_id}/start/")
    assert started.status_code == 200
    assert started.data["status"] == "in_progress"
    vehicle.refresh_from_db()
    assert vehicle.status == Vehicle.Status.ON_TRIP

    # Ingest simulated GPS location
    gps = client.post(
        "/api/v1/tracking/ingest/",
        {
            "vehicle": str(vehicle.id),
            "trip": trip_id,
            "latitude": "12.971600",
            "longitude": "77.594600",
            "speed_kmh": "31.5",
            "is_simulated": True,
        },
    )
    assert gps.status_code == 201
    assert gps.data["is_simulated"] is True

    # Complete trip frees vehicle
    done = client.post(f"/api/v1/trips/{trip_id}/complete/")
    assert done.status_code == 200
    vehicle.refresh_from_db()
    assert vehicle.status == Vehicle.Status.AVAILABLE

    # Maintenance locks vehicle
    maint = client.post(
        "/api/v1/maintenance/",
        {
            "vehicle": str(vehicle.id),
            "maintenance_type": "repair",
            "title": "Brake overhaul",
            "scheduled_date": date.today().isoformat(),
            "status": "in_progress",
        },
    )
    assert maint.status_code == 201
    vehicle.refresh_from_db()
    assert vehicle.status == Vehicle.Status.UNDER_MAINTENANCE

    # Cannot schedule new trip on unavailable vehicle
    blocked = client.post(
        "/api/v1/trips/",
        {
            "route": str(route.id),
            "vehicle": str(vehicle.id),
            "driver": str(driver.id),
            "service_date": date.today().isoformat(),
            "direction": "afternoon_dropoff",
            "scheduled_start": timezone.now().isoformat(),
        },
    )
    assert blocked.status_code == 409


@pytest.mark.django_db
def test_scenario_attendance_notifies_parent(
    auth_as, manager, attendant_user, route, vehicle, driver, student1, parent1_user
):
    m_client = auth_as(manager)
    trip = m_client.post(
        "/api/v1/trips/",
        {
            "route": str(route.id),
            "vehicle": str(vehicle.id),
            "driver": str(driver.id),
            "service_date": date.today().isoformat(),
            "direction": "morning_pickup",
            "scheduled_start": timezone.now().isoformat(),
        },
    ).data

    a_client = auth_as(attendant_user)
    att = a_client.post(
        "/api/v1/attendance/mark/",
        {"trip": trip["id"], "student": str(student1.id), "status": "boarded"},
    )
    assert att.status_code == 201
    assert Notification.objects.filter(
        recipient=parent1_user, event_type="attendance.boarded"
    ).exists()


@pytest.mark.django_db
def test_scenario_invoice_payment_and_receipt(auth_as, accountant, parent1_user, student1):
    client = auth_as(accountant)
    inv_res = client.post(
        "/api/v1/finance/invoices/",
        {
            "student": str(student1.id),
            "period_label": "Jan 2027",
            "base_amount": "3000.00",
            "discount_amount": "500.00",
            "due_date": (date.today() + timedelta(days=10)).isoformat(),
        },
    )
    assert inv_res.status_code == 201
    assert inv_res.data["total_amount"] == "2500.00"
    inv_id = inv_res.data["id"]

    pay_res = client.post(
        "/api/v1/finance/payments/",
        {"invoice": inv_id, "amount": "2500.00", "payment_method": "upi"},
    )
    assert pay_res.status_code == 201
    assert pay_res.data["is_test_payment"] is True
    assert pay_res.data["receipt"]["receipt_number"].startswith("RCPT-")

    inv = Invoice.objects.get(id=inv_id)
    assert inv.status == Invoice.Status.PAID

    # Duplicate payment on fully paid invoice rejected
    dup = client.post(
        "/api/v1/finance/payments/",
        {"invoice": inv_id, "amount": "100.00", "payment_method": "cash"},
    )
    assert dup.status_code == 409

    # Parent can view their child's invoice
    p_client = auth_as(parent1_user)
    p_res = p_client.get("/api/v1/finance/invoices/")
    assert p_res.status_code == 200
    assert any(r["id"] == inv_id for r in p_res.data["results"])


@pytest.mark.django_db
def test_scenario_dashboard_and_route_report(auth_as, school_admin, route):
    client = auth_as(school_admin)
    dash = client.get("/api/v1/reports/dashboard/")
    assert dash.status_code == 200
    assert dash.data["summary"]["total_routes"] >= 1

    rep = client.get("/api/v1/reports/route-utilization/")
    assert rep.status_code == 200
    assert rep.data["count"] >= 1

    csv_rep = client.get("/api/v1/reports/route-utilization/?export=csv")
    assert csv_rep.status_code == 200
    assert "text/csv" in csv_rep["Content-Type"]
