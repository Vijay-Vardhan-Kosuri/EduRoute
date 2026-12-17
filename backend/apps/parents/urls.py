from rest_framework.routers import DefaultRouter

from apps.parents.views import (
    ParentAbsenceReportViewSet,
    ParentProfileViewSet,
    StudentGuardianViewSet,
    TransportRequestViewSet,
)

router = DefaultRouter()
router.register("guardians", StudentGuardianViewSet, basename="student-guardian")
router.register("absences", ParentAbsenceReportViewSet, basename="parent-absence")
router.register("requests", TransportRequestViewSet, basename="transport-request")
router.register("", ParentProfileViewSet, basename="parent-profile")

urlpatterns = router.urls
