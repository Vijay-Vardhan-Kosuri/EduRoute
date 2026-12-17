"""Reusable DRF permission classes and school-level isolation helpers."""

from rest_framework.permissions import BasePermission


class IsSuperAdmin(BasePermission):
    message = "Only Super Admin users may perform this action."

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user and user.is_authenticated and (user.is_superuser or user.has_role("super_admin"))
        )


def HasPermission(permission_code: str):
    """Factory returning a DRF permission class enforcing a specific RBAC permission code.

    Supports both `permission_classes = [HasPermission('code')]` and
    `get_permissions(): return [HasPermission('code')]`.
    """

    class _PermissionCheck(BasePermission):
        message = f"Missing required permission: {permission_code}"

        def __call__(self):
            return self

        def has_permission(self, request, view):
            user = request.user
            if not user or not user.is_authenticated:
                return False
            return user.has_perm_code(permission_code)

        def has_object_permission(self, request, view, obj):
            user = request.user
            if user.is_superuser or user.has_role("super_admin"):
                return True
            if not user.has_perm_code(permission_code):
                return False
            obj_school_id = getattr(obj, "school_id", None)
            if obj_school_id is not None and user.school_id is not None:
                return str(obj_school_id) == str(user.school_id)
            return True

    _PermissionCheck.__name__ = f"HasPermission_{permission_code.replace('.', '_')}"
    return _PermissionCheck()


def HasAnyPermission(*permission_codes: str):
    class _AnyPermissionCheck(BasePermission):
        message = f"Requires one of permissions: {', '.join(permission_codes)}"

        def __call__(self):
            return self

        def has_permission(self, request, view):
            user = request.user
            if not user or not user.is_authenticated:
                return False
            if user.is_superuser or user.has_role("super_admin"):
                return True
            return any(user.has_perm_code(code) for code in permission_codes)

    return _AnyPermissionCheck()


def HasRole(*role_codes: str):
    class _RoleCheck(BasePermission):
        message = f"Requires one of roles: {', '.join(role_codes)}"

        def __call__(self):
            return self

        def has_permission(self, request, view):
            user = request.user
            if not user or not user.is_authenticated:
                return False
            if user.is_superuser or user.has_role("super_admin"):
                return True
            return any(user.has_role(r) for r in role_codes)

    return _RoleCheck()


class SchoolIsolationMixin:
    """ViewSet mixin enforcing school-level queryset scoping and automatic school assignment."""

    school_field = "school"

    def get_school_scoped_queryset(self, qs):
        user = self.request.user
        if user.is_superuser or user.has_role("super_admin"):
            school_param = self.request.query_params.get("school")
            if school_param:
                return qs.filter(**{f"{self.school_field}_id": school_param})
            return qs
        if not user.school_id:
            return qs.none()
        return qs.filter(**{f"{self.school_field}_id": user.school_id})

    def assign_school_on_create(self, serializer):
        user = self.request.user
        if user.is_superuser or user.has_role("super_admin"):
            if self.school_field not in serializer.validated_data and user.school_id:
                return serializer.save(**{self.school_field: user.school})
            return serializer.save()
        return serializer.save(**{self.school_field: user.school})
