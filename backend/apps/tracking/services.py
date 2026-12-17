"""Extensible GPS provider adapters (simulated & hardware) and broadcast service."""

import random
from abc import ABC, abstractmethod
from decimal import Decimal

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.conf import settings
from django.utils import timezone

from apps.core.validators import haversine_distance_km
from apps.tracking.models import GPSLocation


class GPSProviderAdapter(ABC):
    """Abstract adapter for external GPS hardware or tracking providers."""

    @abstractmethod
    def normalize_payload(self, raw_payload: dict) -> dict:
        """Convert provider-specific telemetry payload to standard EduRoute GPS dict."""


class SimulatedGPSAdapter(GPSProviderAdapter):
    is_simulated = True

    def normalize_payload(self, raw_payload: dict) -> dict:
        return {
            "latitude": Decimal(str(raw_payload["latitude"])),
            "longitude": Decimal(str(raw_payload["longitude"])),
            "speed_kmh": Decimal(str(raw_payload.get("speed_kmh", 0))),
            "heading": Decimal(str(raw_payload.get("heading", 0))),
            "accuracy_meters": Decimal(str(raw_payload.get("accuracy_meters", 8.0))),
            "source": "simulated",
            "is_simulated": True,
        }


class GenericHTTPGPSAdapter(GPSProviderAdapter):
    is_simulated = False

    def normalize_payload(self, raw_payload: dict) -> dict:
        return {
            "latitude": Decimal(str(raw_payload["lat"])),
            "longitude": Decimal(str(raw_payload["lng"])),
            "speed_kmh": Decimal(str(raw_payload.get("speed", 0))),
            "heading": Decimal(str(raw_payload.get("course", 0))),
            "accuracy_meters": (
                Decimal(str(raw_payload["accuracy"]))
                if raw_payload.get("accuracy") is not None
                else None
            ),
            "source": "hardware",
            "is_simulated": False,
        }


class TrackingService:
    @staticmethod
    def ingest_location(
        *,
        vehicle,
        trip=None,
        latitude,
        longitude,
        speed_kmh=0,
        heading=0,
        source="simulated",
        is_simulated=True,
    ) -> GPSLocation:
        location = GPSLocation.objects.create(
            vehicle=vehicle,
            trip=trip,
            latitude=latitude,
            longitude=longitude,
            speed_kmh=speed_kmh,
            heading=heading,
            source=source,
            is_simulated=is_simulated,
            recorded_at=timezone.now(),
        )
        TrackingService.broadcast_location(location)
        return location

    @staticmethod
    def broadcast_location(location: GPSLocation) -> None:
        if getattr(settings, "TESTING", False):
            return
        channel_layer = get_channel_layer()
        if not channel_layer:
            return
        payload = {
            "type": "location_update",
            "data": {
                "id": str(location.id),
                "vehicle_id": str(location.vehicle_id),
                "vehicle_code": location.vehicle.fleet_code,
                "trip_id": str(location.trip_id) if location.trip_id else None,
                "latitude": float(location.latitude),
                "longitude": float(location.longitude),
                "speed_kmh": float(location.speed_kmh),
                "heading": float(location.heading),
                "source": location.source,
                "is_simulated": location.is_simulated,
                "is_stale": location.is_stale,
                "recorded_at": location.recorded_at.isoformat(),
            },
        }
        try:
            async_to_sync(channel_layer.group_send)(
                f"tracking_school_{location.vehicle.school_id}", payload
            )
            async_to_sync(channel_layer.group_send)(
                f"tracking_vehicle_{location.vehicle_id}", payload
            )
        except Exception:
            pass

    @staticmethod
    def estimate_eta_minutes(
        current_lat: float,
        current_lng: float,
        target_lat: float,
        target_lng: float,
        speed_kmh: float = 30.0,
    ) -> int:
        dist = haversine_distance_km(current_lat, current_lng, target_lat, target_lng)
        effective_speed = max(12.0, float(speed_kmh) if speed_kmh and speed_kmh > 5 else 28.0)
        return max(1, int(round((dist / effective_speed) * 60)))

    @staticmethod
    def simulate_step_for_trip(trip) -> GPSLocation | None:
        """Advance a simulated GPS point along the route's stops for local development."""
        stops = list(trip.route.route_stops.select_related("bus_stop").order_by("sequence_order"))
        if not stops:
            return None
        last = GPSLocation.objects.filter(vehicle=trip.vehicle).order_by("-recorded_at").first()
        if last and len(stops) >= 2:
            target = stops[-1].bus_stop
            lat = float(last.latitude) + (float(target.latitude) - float(last.latitude)) * 0.15
            lng = float(last.longitude) + (float(target.longitude) - float(last.longitude)) * 0.15
            # Loop back if very close to end
            if (
                haversine_distance_km(lat, lng, float(target.latitude), float(target.longitude))
                < 0.2
            ):
                lat = float(stops[0].bus_stop.latitude)
                lng = float(stops[0].bus_stop.longitude)
        else:
            lat = float(stops[0].bus_stop.latitude)
            lng = float(stops[0].bus_stop.longitude)

        jitter_lat = round(lat + random.uniform(-0.0005, 0.0005), 6)
        jitter_lng = round(lng + random.uniform(-0.0005, 0.0005), 6)
        speed = round(random.uniform(22.0, 44.0), 1)
        return TrackingService.ingest_location(
            vehicle=trip.vehicle,
            trip=trip,
            latitude=Decimal(str(jitter_lat)),
            longitude=Decimal(str(jitter_lng)),
            speed_kmh=Decimal(str(speed)),
            heading=Decimal(str(round(random.uniform(0, 359), 1))),
            source="simulated",
            is_simulated=True,
        )

    @staticmethod
    def get_stale_threshold() -> int:
        return getattr(settings, "GPS_STALE_THRESHOLD_SECONDS", 120)
