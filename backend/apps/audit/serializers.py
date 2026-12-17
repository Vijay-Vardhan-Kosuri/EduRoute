from rest_framework import serializers

from apps.audit.models import AuditLog, LoginActivity


class AuditLogSerializer(serializers.ModelSerializer):
    actor_email = serializers.CharField(source="actor.email", read_only=True, default=None)
    actor_name = serializers.CharField(source="actor.full_name", read_only=True, default=None)

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "actor",
            "actor_email",
            "actor_name",
            "school",
            "action",
            "resource_type",
            "resource_id",
            "ip_address",
            "status_code",
            "details",
            "created_at",
        ]


class LoginActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = LoginActivity
        fields = [
            "id",
            "user",
            "email",
            "success",
            "ip_address",
            "user_agent",
            "failure_reason",
            "created_at",
        ]
