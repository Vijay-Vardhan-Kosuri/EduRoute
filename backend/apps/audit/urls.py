from rest_framework.routers import DefaultRouter

from apps.audit.views import AuditLogViewSet, LoginActivityViewSet

router = DefaultRouter()
router.register("logs", AuditLogViewSet, basename="audit-log")
router.register("logins", LoginActivityViewSet, basename="login-activity")

urlpatterns = router.urls
