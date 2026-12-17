from rest_framework.routers import DefaultRouter

from apps.vehicles.views import FuelRecordViewSet, VehicleDocumentViewSet, VehicleViewSet

router = DefaultRouter()
router.register("documents", VehicleDocumentViewSet, basename="vehicle-document")
router.register("fuel", FuelRecordViewSet, basename="fuel-record")
router.register("", VehicleViewSet, basename="vehicle")

urlpatterns = router.urls
