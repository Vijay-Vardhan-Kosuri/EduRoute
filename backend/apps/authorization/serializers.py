from rest_framework import serializers

from apps.authorization.models import (
    Permission,
    PermissionPolicy,
    Role,
    RolePermission,
    UserRole,
)


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ["id", "code", "name", "module", "description"]


class RolePermissionSerializer(serializers.ModelSerializer):
    permission_code = serializers.CharField(source="permission.code", read_only=True)
    permission_name = serializers.CharField(source="permission.name", read_only=True)
    module = serializers.CharField(source="permission.module", read_only=True)

    class Meta:
        model = RolePermission
        fields = [
            "id",
            "role",
            "permission",
            "permission_code",
            "permission_name",
            "module",
            "is_granted",
            "conditions",
        ]


class RoleSerializer(serializers.ModelSerializer):
    permissions = serializers.SerializerMethodField()
    permission_count = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = [
            "id",
            "code",
            "name",
            "description",
            "hierarchy_level",
            "is_system",
            "is_active",
            "permission_count",
            "permissions",
        ]

    def get_permissions(self, obj) -> list[str]:
        return sorted(
            obj.role_permissions.filter(is_granted=True).values_list("permission__code", flat=True)
        )

    def get_permission_count(self, obj) -> int:
        return obj.role_permissions.filter(is_granted=True).count()


class UserRoleSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source="user.email", read_only=True)
    user_name = serializers.CharField(source="user.full_name", read_only=True)
    role_code = serializers.CharField(source="role.code", read_only=True)
    role_name = serializers.CharField(source="role.name", read_only=True)

    class Meta:
        model = UserRole
        fields = [
            "id",
            "user",
            "user_email",
            "user_name",
            "role",
            "role_code",
            "role_name",
            "school",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class PermissionPolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = PermissionPolicy
        fields = ["id", "name", "description", "module", "rules", "is_active", "updated_at"]
