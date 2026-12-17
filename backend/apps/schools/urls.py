from rest_framework.routers import DefaultRouter

from apps.schools.views import (
    AcademicYearViewSet,
    SchoolSettingViewSet,
    SchoolViewSet,
    SystemSettingViewSet,
)

router = DefaultRouter()
router.register("academic-years", AcademicYearViewSet, basename="academic-year")
router.register("settings", SchoolSettingViewSet, basename="school-setting")
router.register("system-settings", SystemSettingViewSet, basename="system-setting")
router.register("", SchoolViewSet, basename="school")

urlpatterns = router.urls
