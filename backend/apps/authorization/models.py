"""Role, Permission, RolePermission, UserRole, and PermissionPolicy models."""

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Role(TimeStampedModel):
    code = models.CharField(max_length=50, unique=True, db_index=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    hierarchy_level = models.PositiveSmallIntegerField(
        default=10,
        help_text="Lower number indicates higher authority (1 = Super Admin).",
    )
    is_system = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "roles"
        ordering = ["hierarchy_level", "name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class Permission(TimeStampedModel):
    code = models.CharField(max_length=100, unique=True, db_index=True)
    name = models.CharField(max_length=150)
    module = models.CharField(max_length=64, db_index=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = "permissions"
        ordering = ["module", "code"]

    def __str__(self) -> str:
        return self.code


class RolePermission(TimeStampedModel):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_permissions")
    permission = models.ForeignKey(
        Permission, on_delete=models.CASCADE, related_name="permission_roles"
    )
    is_granted = models.BooleanField(default=True)
    conditions = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "role_permissions"
        unique_together = ("role", "permission")

    def __str__(self) -> str:
        state = "ALLOW" if self.is_granted else "DENY"
        return f"{self.role.code} -> {self.permission.code} ({state})"


class UserRole(TimeStampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="user_roles"
    )
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="user_assignments")
    school = models.ForeignKey(
        "schools.School",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="school_user_roles",
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_roles_log",
    )
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "user_roles"
        unique_together = ("user", "role", "school")

    def __str__(self) -> str:
        return f"{self.user.email} -> {self.role.code}"


class PermissionPolicy(TimeStampedModel):
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    module = models.CharField(max_length=64, db_index=True)
    rules = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "permission_policies"
        ordering = ["module", "name"]

    def __str__(self) -> str:
        return self.name
