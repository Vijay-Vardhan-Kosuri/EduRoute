from rest_framework.routers import DefaultRouter

from apps.support.views import SupportTicketViewSet

router = DefaultRouter()
router.register("", SupportTicketViewSet, basename="support-ticket")

urlpatterns = router.urls
