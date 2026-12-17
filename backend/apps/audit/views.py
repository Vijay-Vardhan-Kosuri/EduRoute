from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.audit.models import AuditLog, LoginActivity
from apps.audit.serializers import AuditLogSerializer, LoginActivitySerializer
from apps.authorization.permissions import HasPermission


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated, HasPermission("audit.view")]
    filterset_fields = ["action", "resource_type", "school", "status_code"]
    search_fields = ["action", "resource_type", "resource_id", "actor__email"]
    ordering_fields = ["created_at"]

    def get_queryset(self):
        user = self.request.user
        qs = AuditLog.objects.select_related("actor", "school")
        if user.is_superuser or user.has_role("super_admin"):
            return qs
        if user.school_id:
            return qs.filter(school_id=user.school_id)
        return qs.none()


class LoginActivityViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = LoginActivitySerializer
    permission_classes = [IsAuthenticated, HasPermission("audit.view")]
    filterset_fields = ["success", "email"]
    search_fields = ["email", "ip_address"]
    ordering_fields = ["created_at"]

    def get_queryset(self):
        user = self.request.user
        qs = LoginActivity.objects.select_related("user")
        if user.is_superuser or user.has_role("super_admin"):
            return qs
        if user.school_id:
            return qs.filter(user__school_id=user.school_id)
        return qs.none()
