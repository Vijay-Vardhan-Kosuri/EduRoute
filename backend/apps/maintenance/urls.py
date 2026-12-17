from rest_framework.routers import DefaultRouter

from apps.maintenance.views import MaintenanceRecordViewSet, VehicleInspectionViewSet

router = DefaultRouter()
router.register("inspections", VehicleInspectionViewSet, basename="vehicle-inspection")
router.register("", MaintenanceRecordViewSet, basename="maintenance-record")

urlpatterns = router.urls
