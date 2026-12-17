from rest_framework import serializers

from apps.finance.models import FeeStructure, Invoice, Payment, Receipt


class FeeStructureSerializer(serializers.ModelSerializer):
    route_code = serializers.CharField(source="route.code", read_only=True, default=None)

    class Meta:
        model = FeeStructure
        fields = [
            "id",
            "school",
            "name",
            "route",
            "route_code",
            "frequency",
            "amount",
            "late_fee_amount",
            "description",
            "is_active",
            "created_at",
        ]
        extra_kwargs = {"school": {"required": False}}


class ReceiptSerializer(serializers.ModelSerializer):
    class Meta:
        model = Receipt
        fields = ["id", "receipt_number", "issued_at"]


class PaymentSerializer(serializers.ModelSerializer):
    invoice_number = serializers.CharField(source="invoice.invoice_number", read_only=True)
    student_name = serializers.CharField(source="invoice.student.full_name", read_only=True)
    is_test_payment = serializers.BooleanField(required=False, default=True)
    receipt = ReceiptSerializer(read_only=True)

    class Meta:
        model = Payment
        fields = [
            "id",
            "invoice",
            "invoice_number",
            "student_name",
            "transaction_reference",
            "amount",
            "payment_method",
            "status",
            "is_test_payment",
            "paid_at",
            "notes",
            "receipt",
        ]
        read_only_fields = ["id", "paid_at", "receipt"]
        extra_kwargs = {"transaction_reference": {"required": False}}


class InvoiceSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.full_name", read_only=True)
    admission_number = serializers.CharField(source="student.admission_number", read_only=True)
    balance_due = serializers.ReadOnlyField()
    payments = PaymentSerializer(many=True, read_only=True)

    class Meta:
        model = Invoice
        fields = [
            "id",
            "school",
            "invoice_number",
            "student",
            "student_name",
            "admission_number",
            "fee_structure",
            "period_label",
            "base_amount",
            "discount_amount",
            "late_fee_amount",
            "total_amount",
            "paid_amount",
            "balance_due",
            "due_date",
            "status",
            "notes",
            "payments",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "school",
            "invoice_number",
            "total_amount",
            "paid_amount",
            "created_at",
        ]
