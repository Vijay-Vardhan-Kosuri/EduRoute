from rest_framework.routers import DefaultRouter

from apps.allocations.views import (
    AllocationHistoryViewSet,
    StudentAllocationViewSet,
    TemporaryRouteChangeViewSet,
)

router = DefaultRouter()
router.register("history", AllocationHistoryViewSet, basename="allocation-history")
router.register("temporary-changes", TemporaryRouteChangeViewSet, basename="temp-route-change")
router.register("", StudentAllocationViewSet, basename="allocation")

urlpatterns = router.urls
