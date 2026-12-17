"""Custom User, UserSession, and PasswordResetToken models."""

import uuid

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone

from apps.core.validators import validate_phone


class UserManager(BaseUserManager):
    def create_user(self, email: str, password: str | None = None, **extra_fields):
        if not email:
            raise ValueError("An email address is required.")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email: str, password: str | None = None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        if not extra_fields.get("is_staff"):
            raise ValueError("Superuser must have is_staff=True.")
        if not extra_fields.get("is_superuser"):
            raise ValueError("Superuser must have is_superuser=True.")
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, db_index=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=30, blank=True, validators=[validate_phone])
    school = models.ForeignKey(
        "schools.School",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users",
        db_index=True,
    )
    avatar_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True, db_index=True)
    is_staff = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False)
    is_phone_verified = models.BooleanField(default=False)
    must_change_password = models.BooleanField(default=False)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        db_table = "users"
        ordering = ["first_name", "last_name", "email"]

    def __str__(self) -> str:
        return f"{self.full_name} <{self.email}>"

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip() or self.email

    def get_role_codes(self) -> list[str]:
        if hasattr(self, "_cached_role_codes"):
            return self._cached_role_codes
        codes = list(
            self.user_roles.filter(is_active=True, role__is_active=True)
            .values_list("role__code", flat=True)
            .distinct()
        )
        self._cached_role_codes = codes
        return codes

    def has_role(self, role_code: str) -> bool:
        return role_code in self.get_role_codes()

    def get_permission_codes(self) -> set[str]:
        if self.is_superuser or self.has_role("super_admin"):
            from apps.authorization.models import Permission

            return set(Permission.objects.values_list("code", flat=True))
        if hasattr(self, "_cached_perm_codes"):
            return self._cached_perm_codes
        perms = set(
            self.user_roles.filter(
                is_active=True,
                role__is_active=True,
                role__role_permissions__is_granted=True,
            )
            .values_list("role__role_permissions__permission__code", flat=True)
            .distinct()
        )
        perms.discard(None)
        self._cached_perm_codes = perms
        return perms

    def has_perm_code(self, perm_code: str) -> bool:
        if self.is_superuser or self.has_role("super_admin"):
            return True
        return perm_code in self.get_permission_codes()

    def clear_rbac_cache(self) -> None:
        for attr in ("_cached_role_codes", "_cached_perm_codes"):
            if hasattr(self, attr):
                delattr(self, attr)


class UserSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sessions")
    token_jti = models.CharField(max_length=255, unique=True, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity_at = models.DateTimeField(default=timezone.now)
    is_revoked = models.BooleanField(default=False, db_index=True)

    class Meta:
        db_table = "user_sessions"
        ordering = ["-last_activity_at"]


class PasswordResetToken(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="password_reset_tokens")
    token = models.CharField(max_length=128, unique=True, db_index=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "password_reset_tokens"

    @property
    def is_valid(self) -> bool:
        return self.used_at is None and self.expires_at > timezone.now()
