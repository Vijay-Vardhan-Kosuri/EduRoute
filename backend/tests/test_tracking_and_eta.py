"""Tests for GPS tracking adapters, stale detection, ETA calculation, and simulator."""

from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.tracking.models import GPSLocation
from apps.tracking.services import (
    GenericHTTPGPSAdapter,
    SimulatedGPSAdapter,
    TrackingService,
)


@pytest.mark.django_db
def test_gps_adapters_normalize_payload():
    sim = SimulatedGPSAdapter().normalize_payload(
        {"latitude": 12.97, "longitude": 77.59, "speed_kmh": 30}
    )
    assert sim["is_simulated"] is True
    assert sim["source"] == "simulated"
    assert sim["latitude"] == Decimal("12.97")

    hw = GenericHTTPGPSAdapter().normalize_payload(
        {"lat": 12.97, "lng": 77.59, "speed": 42, "course": 180}
    )
    assert hw["is_simulated"] is False
    assert hw["source"] == "hardware"
    assert hw["speed_kmh"] == Decimal("42")


@pytest.mark.django_db
def test_gps_stale_location_detection(vehicle):
    fresh = GPSLocation.objects.create(
        vehicle=vehicle,
        latitude=Decimal("12.971600"),
        longitude=Decimal("77.594600"),
        recorded_at=timezone.now(),
    )
    assert fresh.is_stale is False

    old = GPSLocation.objects.create(
        vehicle=vehicle,
        latitude=Decimal("12.971600"),
        longitude=Decimal("77.594600"),
        recorded_at=timezone.now() - timedelta(minutes=10),
    )
    assert old.is_stale is True


@pytest.mark.django_db
def test_eta_estimation():
    eta = TrackingService.estimate_eta_minutes(12.9716, 77.5946, 12.9784, 77.6408, speed_kmh=30.0)
    assert isinstance(eta, int)
    assert eta >= 1


@pytest.mark.django_db
def test_invalid_gps_coordinates_rejected(auth_as, manager, vehicle):
    client = auth_as(manager)
    res = client.post(
        "/api/v1/tracking/ingest/",
        {
            "vehicle": str(vehicle.id),
            "latitude": "999.0",
            "longitude": "77.594600",
        },
    )
    assert res.status_code == 400
