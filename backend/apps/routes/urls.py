from rest_framework.routers import DefaultRouter

from apps.routes.views import RouteStopViewSet, RouteViewSet

router = DefaultRouter()
router.register("stops", RouteStopViewSet, basename="route-stop")
router.register("", RouteViewSet, basename="route")

urlpatterns = router.urls
