"""TransportFeeStructure, Invoice, Payment, and Receipt models."""

from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import SchoolScopedModel, TimeStampedModel
from apps.core.validators import validate_positive_decimal


class FeeStructure(SchoolScopedModel):
    class Frequency(models.TextChoices):
        MONTHLY = "monthly", "Monthly"
        QUARTERLY = "quarterly", "Quarterly"
        TERM = "term", "Term-Based"
        ANNUAL = "annual", "Annual"

    name = models.CharField(max_length=120)
    route = models.ForeignKey(
        "routes.Route",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="fee_structures",
    )
    frequency = models.CharField(
        max_length=20, choices=Frequency.choices, default=Frequency.MONTHLY
    )
    amount = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[validate_positive_decimal]
    )
    late_fee_amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=0, validators=[validate_positive_decimal]
    )
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "transport_fees"
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.amount} / {self.frequency})"


class Invoice(SchoolScopedModel):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PARTIAL = "partial", "Partially Paid"
        PAID = "paid", "Paid"
        OVERDUE = "overdue", "Overdue"
        CANCELLED = "cancelled", "Cancelled"

    invoice_number = models.CharField(max_length=50, unique=True, db_index=True)
    student = models.ForeignKey(
        "students.Student", on_delete=models.CASCADE, related_name="transport_invoices"
    )
    fee_structure = models.ForeignKey(
        FeeStructure, on_delete=models.SET_NULL, null=True, blank=True, related_name="invoices"
    )
    period_label = models.CharField(max_length=60)
    base_amount = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[validate_positive_decimal]
    )
    discount_amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=0, validators=[validate_positive_decimal]
    )
    late_fee_amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=0, validators=[validate_positive_decimal]
    )
    total_amount = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[validate_positive_decimal]
    )
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    due_date = models.DateField(db_index=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True
    )
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "invoices"
        ordering = ["-due_date", "-created_at"]

    def __str__(self) -> str:
        return f"{self.invoice_number} - {self.student.admission_number} ({self.status})"

    @property
    def balance_due(self) -> Decimal:
        return max(Decimal("0.00"), self.total_amount - self.paid_amount)

    def recalculate_status(self) -> None:
        if self.status == self.Status.CANCELLED:
            return
        if self.paid_amount >= self.total_amount:
            self.status = self.Status.PAID
        elif self.paid_amount > 0:
            self.status = self.Status.PARTIAL
        elif self.due_date < timezone.now().date():
            self.status = self.Status.OVERDUE
        else:
            self.status = self.Status.PENDING
        self.save(update_fields=["status", "paid_amount", "updated_at"])


class Payment(SchoolScopedModel):
    class Method(models.TextChoices):
        CASH = "cash", "Cash"
        BANK_TRANSFER = "bank_transfer", "Bank Transfer"
        UPI = "upi", "UPI"
        CARD_GATEWAY = "card_gateway", "Card (Gateway)"
        CHEQUE = "cheque", "Cheque"

    class Status(models.TextChoices):
        COMPLETED = "completed", "Completed"
        PENDING = "pending", "Pending"
        FAILED = "failed", "Failed"
        REFUNDED = "refunded", "Refunded"

    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="payments")
    transaction_reference = models.CharField(max_length=100, unique=True, db_index=True)
    amount = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[validate_positive_decimal]
    )
    payment_method = models.CharField(
        max_length=24, choices=Method.choices, default=Method.BANK_TRANSFER
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.COMPLETED)
    is_test_payment = models.BooleanField(default=True)
    paid_at = models.DateTimeField(default=timezone.now)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "payments"
        ordering = ["-paid_at"]

    def __str__(self) -> str:
        return f"{self.transaction_reference} ({self.amount})"


class Receipt(TimeStampedModel):
    payment = models.OneToOneField(Payment, on_delete=models.CASCADE, related_name="receipt")
    receipt_number = models.CharField(max_length=60, unique=True, db_index=True)
    issued_at = models.DateTimeField(default=timezone.now)
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        db_table = "receipts"
        ordering = ["-issued_at"]
