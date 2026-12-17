"""Finance service for invoice generation, payment recording, and receipts."""

import uuid
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.core.exceptions import ConflictError, DomainError
from apps.finance.models import Invoice, Payment, Receipt


class FinanceService:
    @staticmethod
    @transaction.atomic
    def generate_invoice(
        *,
        student,
        fee_structure=None,
        period_label,
        base_amount,
        discount_amount=0,
        late_fee_amount=0,
        due_date,
        notes="",
    ) -> Invoice:
        base = Decimal(str(base_amount))
        discount = Decimal(str(discount_amount or 0))
        late = Decimal(str(late_fee_amount or 0))
        total = max(Decimal("0.00"), base - discount + late)
        seq = uuid.uuid4().hex[:6].upper()
        invoice_number = f"INV-{timezone.now().strftime('%Y%m')}-{seq}"
        return Invoice.objects.create(
            school=student.school,
            invoice_number=invoice_number,
            student=student,
            fee_structure=fee_structure,
            period_label=period_label,
            base_amount=base,
            discount_amount=discount,
            late_fee_amount=late,
            total_amount=total,
            due_date=due_date,
            status=Invoice.Status.PENDING,
            notes=notes,
        )

    @staticmethod
    @transaction.atomic
    def record_payment(
        *,
        invoice: Invoice,
        amount,
        payment_method,
        transaction_reference=None,
        is_test_payment=True,
        recorded_by=None,
        notes="",
    ) -> tuple[Payment, Receipt]:
        amt = Decimal(str(amount))
        if amt <= 0:
            raise DomainError("Payment amount must be greater than zero.")
        if invoice.status == Invoice.Status.PAID:
            raise ConflictError(f"Invoice {invoice.invoice_number} is already fully paid.")
        if invoice.status == Invoice.Status.CANCELLED:
            raise DomainError("Cannot record payment on a cancelled invoice.")
        if amt > invoice.balance_due:
            raise DomainError(
                f"Payment amount ({amt}) exceeds outstanding balance ({invoice.balance_due})."
            )

        if transaction_reference:
            if Payment.objects.filter(transaction_reference=transaction_reference).exists():
                raise ConflictError("Duplicate transaction reference detected.")
        else:
            transaction_reference = f"TXN-{uuid.uuid4().hex[:10].upper()}"

        payment = Payment.objects.create(
            school=invoice.school,
            invoice=invoice,
            transaction_reference=transaction_reference,
            amount=amt,
            payment_method=payment_method,
            status=Payment.Status.COMPLETED,
            is_test_payment=is_test_payment,
            recorded_by=recorded_by,
            notes=notes,
        )
        invoice.paid_amount = invoice.paid_amount + amt
        invoice.recalculate_status()

        receipt = Receipt.objects.create(
            payment=payment,
            receipt_number=f"RCPT-{timezone.now().strftime('%Y%m')}-{uuid.uuid4().hex[:6].upper()}",
            issued_by=recorded_by,
        )
        return payment, receipt
