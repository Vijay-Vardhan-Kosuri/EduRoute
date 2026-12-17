"""SupportTicket and TicketMessage models."""

from django.conf import settings
from django.db import models

from apps.core.models import SchoolScopedModel, TimeStampedModel


class SupportTicket(SchoolScopedModel):
    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        URGENT = "urgent", "Urgent"

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        IN_PROGRESS = "in_progress", "In Progress"
        WAITING = "waiting", "Waiting on Reporter"
        RESOLVED = "resolved", "Resolved"
        CLOSED = "closed", "Closed"

    class Category(models.TextChoices):
        ROUTE = "route", "Route & Stop"
        DELAY = "delay", "Bus Delay"
        DRIVER = "driver", "Driver / Staff"
        FEE = "fee", "Fees & Billing"
        SAFETY = "safety", "Safety Concern"
        OTHER = "other", "General"

    ticket_number = models.CharField(max_length=40, unique=True, db_index=True)
    subject = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=24, choices=Category.choices, default=Category.OTHER)
    priority = models.CharField(max_length=16, choices=Priority.choices, default=Priority.MEDIUM)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.OPEN, db_index=True
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="created_tickets"
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_tickets",
    )
    resolution_notes = models.TextField(blank=True)

    class Meta:
        db_table = "support_tickets"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.ticket_number} - {self.subject}"


class TicketMessage(TimeStampedModel):
    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    message = models.TextField()
    is_internal = models.BooleanField(default=False)

    class Meta:
        db_table = "ticket_messages"
        ordering = ["created_at"]
