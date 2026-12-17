from rest_framework.routers import DefaultRouter

from apps.stops.views import BusStopViewSet

router = DefaultRouter()
router.register("", BusStopViewSet, basename="bus-stop")

urlpatterns = router.urls
