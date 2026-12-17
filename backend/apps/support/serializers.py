from rest_framework import serializers

from apps.support.models import SupportTicket, TicketMessage


class TicketMessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source="sender.full_name", read_only=True)

    class Meta:
        model = TicketMessage
        fields = ["id", "ticket", "sender", "sender_name", "message", "is_internal", "created_at"]
        read_only_fields = ["id", "sender", "created_at"]


class SupportTicketSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True)
    assigned_to_name = serializers.CharField(
        source="assigned_to.full_name", read_only=True, default=None
    )
    messages = TicketMessageSerializer(many=True, read_only=True)

    class Meta:
        model = SupportTicket
        fields = [
            "id",
            "school",
            "ticket_number",
            "subject",
            "description",
            "category",
            "priority",
            "status",
            "created_by",
            "created_by_name",
            "assigned_to",
            "assigned_to_name",
            "resolution_notes",
            "messages",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "school",
            "ticket_number",
            "created_by",
            "created_at",
            "updated_at",
        ]
