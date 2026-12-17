from rest_framework.routers import DefaultRouter

from apps.staff.views import (
    AttendantProfileViewSet,
    DriverPerformanceViewSet,
    DriverProfileViewSet,
    StaffAttendanceViewSet,
)

router = DefaultRouter()
router.register("drivers", DriverProfileViewSet, basename="driver")
router.register("attendants", AttendantProfileViewSet, basename="attendant")
router.register("attendance", StaffAttendanceViewSet, basename="staff-attendance")
router.register("performance", DriverPerformanceViewSet, basename="driver-performance")

urlpatterns = router.urls
