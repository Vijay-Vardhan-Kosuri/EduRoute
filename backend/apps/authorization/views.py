from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.audit.services import AuditService
from apps.authorization.models import (
    Permission,
    PermissionPolicy,
    Role,
    RolePermission,
    UserRole,
)
from apps.authorization.permissions import HasPermission, IsSuperAdmin
from apps.authorization.serializers import (
    PermissionPolicySerializer,
    PermissionSerializer,
    RolePermissionSerializer,
    RoleSerializer,
    UserRoleSerializer,
)


class RoleViewSet(viewsets.ModelViewSet):
    serializer_class = RoleSerializer
    queryset = Role.objects.prefetch_related("role_permissions__permission").all()
    search_fields = ["code", "name", "description"]
    filterset_fields = ["is_active", "is_system"]

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "set_permissions"):
            return [IsAuthenticated(), IsSuperAdmin()]
        return [IsAuthenticated(), HasPermission("rbac.view")]

    @action(detail=True, methods=["post"], url_path="set-permissions")
    def set_permissions(self, request, pk=None):
        role = self.get_object()
        codes = request.data.get("permission_codes", [])
        if not isinstance(codes, list):
            return Response(
                {"detail": "permission_codes must be a list of strings."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        RolePermission.objects.filter(role=role).delete()
        perms = Permission.objects.filter(code__in=codes)
        RolePermission.objects.bulk_create(
            [RolePermission(role=role, permission=p, is_granted=True) for p in perms]
        )
        AuditService.log(
            actor=request.user,
            action="rbac.role_permissions_updated",
            resource_type="role",
            resource_id=str(role.id),
            details={"role": role.code, "permission_count": perms.count()},
            request=request,
        )
        return Response(RoleSerializer(role).data)


class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PermissionSerializer
    queryset = Permission.objects.all()
    permission_classes = [IsAuthenticated, HasPermission("rbac.view")]
    filterset_fields = ["module"]
    search_fields = ["code", "name", "module"]


class UserRoleViewSet(viewsets.ModelViewSet):
    serializer_class = UserRoleSerializer
    filterset_fields = ["user", "role", "school", "is_active"]

    def get_queryset(self):
        user = self.request.user
        qs = UserRole.objects.select_related("user", "role", "school")
        if user.is_superuser or user.has_role("super_admin"):
            return qs
        if user.school_id:
            return qs.filter(school_id=user.school_id)
        return qs.none()

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("rbac.manage")]
        return [IsAuthenticated(), HasPermission("rbac.view")]

    def perform_create(self, serializer):
        instance = serializer.save(assigned_by=self.request.user)
        instance.user.clear_rbac_cache()
        AuditService.log(
            actor=self.request.user,
            action="rbac.user_role_assigned",
            resource_type="user_role",
            resource_id=str(instance.id),
            details={"user": instance.user.email, "role": instance.role.code},
            request=self.request,
        )


class PermissionPolicyViewSet(viewsets.ModelViewSet):
    serializer_class = PermissionPolicySerializer
    queryset = PermissionPolicy.objects.all()
    permission_classes = [IsAuthenticated, IsSuperAdmin]
    filterset_fields = ["module", "is_active"]


class RolePermissionViewSet(viewsets.ModelViewSet):
    serializer_class = RolePermissionSerializer
    queryset = RolePermission.objects.select_related("role", "permission").all()
    permission_classes = [IsAuthenticated, IsSuperAdmin]
    filterset_fields = ["role", "permission", "is_granted"]
