from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.tracking.views import (
    GPSDeviceViewSet,
    GPSHistoryView,
    GPSIngestView,
    GPSSimulateStepView,
    LiveFleetTrackingView,
)

router = DefaultRouter()
router.register("devices", GPSDeviceViewSet, basename="gps-device")
router.register("history", GPSHistoryView, basename="gps-history")

urlpatterns = [
    path("live/", LiveFleetTrackingView.as_view(), name="tracking-live"),
    path("ingest/", GPSIngestView.as_view(), name="tracking-ingest"),
    path("simulate-step/", GPSSimulateStepView.as_view(), name="tracking-simulate"),
    path("", include(router.urls)),
]
