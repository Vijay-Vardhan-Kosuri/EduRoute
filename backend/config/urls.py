"""Root URL configuration for EduRoute API v1."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

from apps.core.views import HealthCheckView, SystemMetadataView

api_v1_patterns = [
    path("health/", HealthCheckView.as_view(), name="api-health"),
    path("meta/", SystemMetadataView.as_view(), name="api-meta"),
    path("auth/", include("apps.accounts.urls")),
    path("rbac/", include("apps.authorization.urls")),
    path("schools/", include("apps.schools.urls")),
    path("students/", include("apps.students.urls")),
    path("parents/", include("apps.parents.urls")),
    path("staff/", include("apps.staff.urls")),
    path("vehicles/", include("apps.vehicles.urls")),
    path("stops/", include("apps.stops.urls")),
    path("routes/", include("apps.routes.urls")),
    path("allocations/", include("apps.allocations.urls")),
    path("trips/", include("apps.trips.urls")),
    path("tracking/", include("apps.tracking.urls")),
    path("attendance/", include("apps.attendance.urls")),
    path("notifications/", include("apps.notifications.urls")),
    path("finance/", include("apps.finance.urls")),
    path("maintenance/", include("apps.maintenance.urls")),
    path("incidents/", include("apps.incidents.urls")),
    path("reports/", include("apps.reports.urls")),
    path("support/", include("apps.support.urls")),
    path("audit/", include("apps.audit.urls")),
]

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include((api_v1_patterns, "v1"))),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
