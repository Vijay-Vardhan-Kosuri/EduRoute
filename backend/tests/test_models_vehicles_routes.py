"""Unit tests for Vehicle, Driver, BusStop, and Route models & validation."""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from apps.core.validators import haversine_distance_km
from apps.routes.models import RouteStop
from apps.stops.models import BusStop
from apps.vehicles.models import Vehicle


@pytest.mark.django_db
def test_vehicle_operational_and_expiry_properties(school):
    v = Vehicle.objects.create(
        school=school,
        fleet_code="V-EXP",
        registration_number="KA-01-X-0001",
        manufacturer="Eicher",
        model="Skyline",
        seating_capacity=30,
        insurance_expiry=date.today() + timedelta(days=10),
        status=Vehicle.Status.AVAILABLE,
    )
    assert v.is_operational is True
    assert v.has_expiring_documents is True

    v.status = Vehicle.Status.UNDER_MAINTENANCE
    v.save()
    assert v.is_operational is False


@pytest.mark.django_db
def test_driver_license_validity(driver):
    assert driver.is_license_valid is True
    assert driver.can_take_trip is True

    driver.license_expiry = date.today() - timedelta(days=1)
    driver.save()
    assert driver.is_license_valid is False
    assert driver.can_take_trip is False


@pytest.mark.django_db
def test_route_distance_recalculation(school, route, stop):
    stop2 = BusStop.objects.create(
        school=school,
        code="TS-2",
        name="East Gate Stop",
        latitude=Decimal("12.978400"),
        longitude=Decimal("77.640800"),
    )
    RouteStop.objects.create(route=route, bus_stop=stop2, sequence_order=2)
    dist = route.recalculate_distance()
    expected = haversine_distance_km(12.9716, 77.5946, 12.9784, 77.6408)
    assert dist == expected
    assert route.estimated_duration_minutes >= 15
