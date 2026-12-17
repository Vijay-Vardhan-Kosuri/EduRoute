from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.accounts.models import User, UserSession
from apps.authorization.models import Role, UserRole


class UserSummarySerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    roles = serializers.SerializerMethodField()
    school_name = serializers.CharField(source="school.name", read_only=True, default=None)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "phone",
            "school",
            "school_name",
            "roles",
            "is_active",
            "is_email_verified",
            "last_login",
            "created_at",
        ]
        read_only_fields = ["id", "last_login", "created_at"]

    def get_roles(self, obj) -> list[str]:
        return obj.get_role_codes()


class UserDetailSerializer(UserSummarySerializer):
    permissions = serializers.SerializerMethodField()

    class Meta(UserSummarySerializer.Meta):
        fields = UserSummarySerializer.Meta.fields + [
            "permissions",
            "avatar_url",
            "must_change_password",
        ]

    def get_permissions(self, obj) -> list[str]:
        return sorted(obj.get_permission_codes())


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    role_codes = serializers.ListField(
        child=serializers.CharField(), write_only=True, required=False, default=list
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "phone",
            "school",
            "password",
            "role_codes",
            "is_active",
        ]
        read_only_fields = ["id"]

    def validate_email(self, value: str) -> str:
        return value.lower().strip()

    def create(self, validated_data):
        role_codes = validated_data.pop("role_codes", [])
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, **validated_data)
        for code in role_codes:
            role = Role.objects.filter(code=code, is_active=True).first()
            if role:
                UserRole.objects.get_or_create(
                    user=user, role=role, defaults={"school": user.school, "is_active": True}
                )
        return user


class EduRouteTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        email = attrs.get("email", "").lower().strip()
        attrs["email"] = email
        data = super().validate(attrs)
        user = self.user
        data["user"] = UserDetailSerializer(user).data
        return data

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["email"] = user.email
        token["full_name"] = user.full_name
        token["roles"] = user.get_role_codes()
        token["school_id"] = str(user.school_id) if user.school_id else None
        return token


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_current_password(self, value):
        user = self.context["request"].user
        if not authenticate(username=user.email, password=value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=8)


class UserSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSession
        fields = ["id", "ip_address", "user_agent", "created_at", "last_activity_at", "is_revoked"]
        read_only_fields = fields
