"""Reusable validators for coordinates, phone numbers, uploads, and registrations."""

import re
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError

PHONE_REGEX = re.compile(r"^\+?[0-9\-\s()]{7,20}$")
ALLOWED_UPLOAD_EXTENSIONS = {".jpg", ".jpeg", ".png", ".pdf", ".csv", ".xlsx"}


def validate_latitude(value):
    dec = Decimal(str(value))
    if dec < Decimal("-90") or dec > Decimal("90"):
        raise ValidationError("Latitude must be between -90 and 90 degrees.")


def validate_longitude(value):
    dec = Decimal(str(value))
    if dec < Decimal("-180") or dec > Decimal("180"):
        raise ValidationError("Longitude must be between -180 and 180 degrees.")


def validate_phone(value: str):
    if value and not PHONE_REGEX.match(value.strip()):
        raise ValidationError("Enter a valid phone number.")


def validate_file_upload(uploaded_file):
    max_bytes = getattr(settings, "MAX_UPLOAD_SIZE_MB", 10) * 1024 * 1024
    if uploaded_file.size > max_bytes:
        raise ValidationError(f"File size must not exceed {settings.MAX_UPLOAD_SIZE_MB} MB.")
    name = uploaded_file.name.lower()
    if not any(name.endswith(ext) for ext in ALLOWED_UPLOAD_EXTENSIONS):
        raise ValidationError(
            f"Unsupported file type. Allowed: {', '.join(sorted(ALLOWED_UPLOAD_EXTENSIONS))}."
        )


def validate_positive_decimal(value):
    if value is not None and Decimal(str(value)) < Decimal("0"):
        raise ValidationError("Value must be zero or positive.")


def haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle distance in kilometers between two GPS coordinates."""
    import math

    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)
