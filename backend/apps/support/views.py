import uuid

from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasPermission, SchoolIsolationMixin
from apps.support.models import SupportTicket, TicketMessage
from apps.support.serializers import SupportTicketSerializer, TicketMessageSerializer


class SupportTicketViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = SupportTicketSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["school", "category", "priority", "status"]
    search_fields = ["ticket_number", "subject", "description"]

    def get_queryset(self):
        user = self.request.user
        qs = SupportTicket.objects.select_related("created_by", "assigned_to").prefetch_related(
            "messages__sender"
        )
        if (
            user.is_superuser
            or user.has_role("super_admin")
            or user.has_perm_code("support.manage")
        ):
            return self.get_school_scoped_queryset(qs)
        return qs.filter(created_by=user)

    def perform_create(self, serializer):
        ticket_number = f"TKT-{timezone.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:5].upper()}"
        serializer.save(
            school=self.request.user.school,
            ticket_number=ticket_number,
            created_by=self.request.user,
        )

    @action(detail=True, methods=["post"])
    def reply(self, request, pk=None):
        ticket = self.get_object()
        is_internal = bool(request.data.get("is_internal", False)) and request.user.has_perm_code(
            "support.manage"
        )
        msg = TicketMessage.objects.create(
            ticket=ticket,
            sender=request.user,
            message=request.data.get("message", ""),
            is_internal=is_internal,
        )
        return Response(TicketMessageSerializer(msg).data, status=201)

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticated, HasPermission("support.manage")],
    )
    def resolve(self, request, pk=None):
        ticket = self.get_object()
        ticket.status = SupportTicket.Status.RESOLVED
        ticket.resolution_notes = request.data.get("resolution_notes", ticket.resolution_notes)
        ticket.save(update_fields=["status", "resolution_notes", "updated_at"])
        return Response(SupportTicketSerializer(ticket).data)
