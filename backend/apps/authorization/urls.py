from rest_framework.routers import DefaultRouter

from apps.authorization.views import (
    PermissionPolicyViewSet,
    PermissionViewSet,
    RolePermissionViewSet,
    RoleViewSet,
    UserRoleViewSet,
)

router = DefaultRouter()
router.register("roles", RoleViewSet, basename="role")
router.register("permissions", PermissionViewSet, basename="permission")
router.register("role-permissions", RolePermissionViewSet, basename="role-permission")
router.register("user-roles", UserRoleViewSet, basename="user-role")
router.register("policies", PermissionPolicyViewSet, basename="permission-policy")

urlpatterns = router.urls
