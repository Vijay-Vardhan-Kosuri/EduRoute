"""RBAC seeding and authorization helper services."""

from django.db import transaction

from apps.authorization.constants import (
    PERMISSION_DEFINITIONS,
    ROLE_DEFINITIONS,
    ROLE_PERMISSIONS_MATRIX,
)
from apps.authorization.models import Permission, Role, RolePermission, UserRole


class AuthorizationService:
    @staticmethod
    @transaction.atomic
    def seed_default_rbac() -> dict[str, int]:
        role_map = {}
        for code, name, description, level in ROLE_DEFINITIONS:
            role, _ = Role.objects.update_or_create(
                code=code,
                defaults={
                    "name": name,
                    "description": description,
                    "hierarchy_level": level,
                    "is_system": True,
                    "is_active": True,
                },
            )
            role_map[code] = role

        perm_map = {}
        for code, name, module in PERMISSION_DEFINITIONS:
            perm, _ = Permission.objects.update_or_create(
                code=code,
                defaults={"name": name, "module": module},
            )
            perm_map[code] = perm

        mapping_count = 0
        for role_code, perm_codes in ROLE_PERMISSIONS_MATRIX.items():
            role = role_map[role_code]
            for perm_code in perm_codes:
                perm = perm_map.get(perm_code)
                if perm:
                    RolePermission.objects.update_or_create(
                        role=role,
                        permission=perm,
                        defaults={"is_granted": True},
                    )
                    mapping_count += 1

        return {
            "roles": len(role_map),
            "permissions": len(perm_map),
            "mappings": mapping_count,
        }

    @staticmethod
    def assign_role(user, role_code: str, school=None, assigned_by=None) -> UserRole:
        role = Role.objects.get(code=role_code, is_active=True)
        ur, _ = UserRole.objects.update_or_create(
            user=user,
            role=role,
            school=school or user.school,
            defaults={"is_active": True, "assigned_by": assigned_by},
        )
        user.clear_rbac_cache()
        return ur

    @staticmethod
    def revoke_role(user, role_code: str) -> None:
        UserRole.objects.filter(user=user, role__code=role_code).update(is_active=False)
        user.clear_rbac_cache()

    @staticmethod
    def is_parent_of_student(user, student) -> bool:
        if user.is_superuser or user.has_role("super_admin"):
            return True
        from apps.parents.models import StudentGuardian

        return StudentGuardian.objects.filter(
            parent__user=user,
            student=student,
            is_active=True,
        ).exists()

    @staticmethod
    def get_parent_student_ids(user) -> list:
        from apps.parents.models import StudentGuardian

        return list(
            StudentGuardian.objects.filter(parent__user=user, is_active=True).values_list(
                "student_id", flat=True
            )
        )
