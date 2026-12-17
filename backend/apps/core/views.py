"""Core health check and system metadata endpoints."""

from django.conf import settings
from django.db import connection
from django.utils import timezone
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        db_ok = True
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
        except Exception:
            db_ok = False

        status_code = 200 if db_ok else 503
        return Response(
            {
                "status": "healthy" if db_ok else "degraded",
                "database": "connected" if db_ok else "error",
                "timestamp": timezone.now().isoformat(),
                "version": "1.0.0",
                "gps_provider": settings.GPS_PROVIDER,
            },
            status=status_code,
        )


class SystemMetadataView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response(
            {
                "name": "EduRoute",
                "title": "EduRoute - School Transport Management System",
                "version": "1.0.0",
                "api_version": "v1",
                "gps_provider": settings.GPS_PROVIDER,
                "gps_simulated": settings.GPS_PROVIDER == "simulated",
                "gps_stale_threshold_seconds": settings.GPS_STALE_THRESHOLD_SECONDS,
                "payment_gateway": settings.PAYMENT_GATEWAY,
                "payment_test_mode": settings.PAYMENT_GATEWAY == "test_adapter",
            }
        )
