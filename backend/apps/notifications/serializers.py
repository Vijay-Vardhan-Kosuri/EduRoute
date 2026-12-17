from rest_framework import serializers

from apps.notifications.models import (
    Notification,
    NotificationPreference,
    NotificationTemplate,
)


class NotificationSerializer(serializers.ModelSerializer):
    recipient_email = serializers.CharField(source="recipient.email", read_only=True)

    class Meta:
        model = Notification
        fields = [
            "id",
            "recipient",
            "recipient_email",
            "event_type",
            "channel",
            "title",
            "message",
            "status",
            "is_read",
            "read_at",
            "retry_count",
            "metadata",
            "created_at",
        ]
        read_only_fields = ["id", "created_at", "read_at"]


class NotificationTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationTemplate
        fields = ["id", "code", "name", "channel", "subject_template", "body_template", "is_active"]


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationPreference
        fields = [
            "id",
            "in_app_enabled",
            "email_enabled",
            "sms_enabled",
            "web_push_enabled",
            "boarding_alerts",
            "delay_alerts",
            "fee_reminders",
            "emergency_alerts",
        ]
