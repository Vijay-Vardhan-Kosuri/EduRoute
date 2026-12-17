"""Shared pytest fixtures for EduRoute backend test suite."""

from datetime import date, timedelta
from decimal import Decimal

import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.authorization.services import AuthorizationService
from apps.parents.models import ParentProfile, StudentGuardian
from apps.routes.models import Route, RouteStop
from apps.schools.models import School
from apps.staff.models import AttendantProfile, DriverProfile
from apps.stops.models import BusStop
from apps.students.models import Student
from apps.vehicles.models import Vehicle


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def rbac(db):
    return AuthorizationService.seed_default_rbac()


@pytest.fixture
def school(db):
    return School.objects.create(
        code="TEST-01",
        name="Test International School",
        address="10 Main Road",
        city="Bengaluru",
        state="Karnataka",
        phone="+91 80 1234 5678",
        email="info@test.edu",
    )


@pytest.fixture
def other_school(db):
    return School.objects.create(
        code="TEST-02",
        name="Other Academy",
        address="20 Cross Road",
        city="Mysuru",
        state="Karnataka",
        phone="+91 80 9999 0000",
        email="info@other.edu",
    )


def _make_role_user(email, role_code, school, is_super=False):
    user = User.objects.create_user(
        email=email,
        password="TestPassword@123!",
        first_name=role_code.replace("_", " ").title(),
        last_name="User",
        school=None if is_super else school,
        is_superuser=is_super,
        is_staff=is_super,
    )
    AuthorizationService.assign_role(user, role_code, school=None if is_super else school)
    return user


@pytest.fixture
def super_admin(db, rbac, school):
    return _make_role_user("super@test.local", "super_admin", school, is_super=True)


@pytest.fixture
def school_admin(db, rbac, school):
    return _make_role_user("admin@test.local", "school_admin", school)


@pytest.fixture
def manager(db, rbac, school):
    return _make_role_user("manager@test.local", "transport_manager", school)


@pytest.fixture
def accountant(db, rbac, school):
    return _make_role_user("accountant@test.local", "accountant", school)


@pytest.fixture
def driver_user(db, rbac, school):
    return _make_role_user("driver@test.local", "driver", school)


@pytest.fixture
def attendant_user(db, rbac, school):
    return _make_role_user("attendant@test.local", "bus_attendant", school)


@pytest.fixture
def parent1_user(db, rbac, school):
    return _make_role_user("parent1@test.local", "parent", school)


@pytest.fixture
def parent2_user(db, rbac, school):
    return _make_role_user("parent2@test.local", "parent", school)


@pytest.fixture
def driver(driver_user, school):
    return DriverProfile.objects.create(
        school=school,
        user=driver_user,
        employee_id="D-100",
        license_number="KA01-TEST-100",
        license_expiry=date.today() + timedelta(days=365),
        experience_years=5,
    )


@pytest.fixture
def attendant(attendant_user, school):
    return AttendantProfile.objects.create(
        school=school,
        user=attendant_user,
        employee_id="A-100",
        first_aid_certified=True,
    )


@pytest.fixture
def vehicle(school):
    return Vehicle.objects.create(
        school=school,
        fleet_code="TBUS-01",
        registration_number="KA-01-T-1001",
        manufacturer="Tata",
        model="Starbus",
        seating_capacity=2,  # Intentionally small for capacity limit testing
        status=Vehicle.Status.AVAILABLE,
    )


@pytest.fixture
def stop(school):
    return BusStop.objects.create(
        school=school,
        code="TS-1",
        name="Central Park Stop",
        latitude=Decimal("12.971600"),
        longitude=Decimal("77.594600"),
    )


@pytest.fixture
def route(school, vehicle, driver, attendant, stop):
    r = Route.objects.create(
        school=school,
        code="TR-01",
        name="Test Route One",
        start_point="Central Park",
        end_point="Campus",
        assigned_vehicle=vehicle,
        assigned_driver=driver,
        assigned_attendant=attendant,
    )
    RouteStop.objects.create(route=r, bus_stop=stop, sequence_order=1)
    return r


@pytest.fixture
def student1(school, parent1_user):
    s = Student.objects.create(
        school=school,
        admission_number="ADM-001",
        first_name="Alice",
        last_name="ParentOne",
        class_name="Grade 5",
    )
    p, _ = ParentProfile.objects.get_or_create(user=parent1_user, defaults={"school": school})
    StudentGuardian.objects.create(student=s, parent=p, relationship="mother", is_primary=True)
    return s


@pytest.fixture
def student2(school, parent2_user):
    s = Student.objects.create(
        school=school,
        admission_number="ADM-002",
        first_name="Bob",
        last_name="ParentTwo",
        class_name="Grade 6",
    )
    p, _ = ParentProfile.objects.get_or_create(user=parent2_user, defaults={"school": school})
    StudentGuardian.objects.create(student=s, parent=p, relationship="father", is_primary=True)
    return s


@pytest.fixture
def auth_as(api_client):
    def _auth(user):
        api_client.force_authenticate(user=user)
        return api_client

    return _auth
