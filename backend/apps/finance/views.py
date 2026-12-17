from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasPermission, SchoolIsolationMixin
from apps.authorization.services import AuthorizationService
from apps.finance.models import FeeStructure, Invoice, Payment
from apps.finance.serializers import (
    FeeStructureSerializer,
    InvoiceSerializer,
    PaymentSerializer,
)
from apps.finance.services import FinanceService


class FeeStructureViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = FeeStructureSerializer
    filterset_fields = ["school", "route", "frequency", "is_active"]
    search_fields = ["name", "description"]

    def get_queryset(self):
        return self.get_school_scoped_queryset(FeeStructure.objects.select_related("route"))

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("finance.manage")]
        return [IsAuthenticated(), HasPermission("finance.view")]

    def perform_create(self, serializer):
        self.assign_school_on_create(serializer)


class InvoiceViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = InvoiceSerializer
    filterset_fields = ["school", "student", "status", "period_label"]
    search_fields = [
        "invoice_number",
        "student__first_name",
        "student__last_name",
        "student__admission_number",
    ]
    ordering_fields = ["due_date", "total_amount", "status", "created_at"]

    def get_queryset(self):
        user = self.request.user
        qs = Invoice.objects.select_related("student", "fee_structure").prefetch_related(
            "payments__receipt"
        )
        if (
            user.has_role("parent")
            and not user.has_role("school_admin")
            and not user.has_role("accountant")
            and not user.is_superuser
        ):
            return qs.filter(student_id__in=AuthorizationService.get_parent_student_ids(user))
        return self.get_school_scoped_queryset(qs)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("finance.manage")]
        return [IsAuthenticated(), HasPermission("finance.view")]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        inv = FinanceService.generate_invoice(
            student=serializer.validated_data["student"],
            fee_structure=serializer.validated_data.get("fee_structure"),
            period_label=serializer.validated_data["period_label"],
            base_amount=serializer.validated_data["base_amount"],
            discount_amount=serializer.validated_data.get("discount_amount", 0),
            late_fee_amount=serializer.validated_data.get("late_fee_amount", 0),
            due_date=serializer.validated_data["due_date"],
            notes=serializer.validated_data.get("notes", ""),
        )
        return Response(InvoiceSerializer(inv).data, status=status.HTTP_201_CREATED)


class PaymentViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = PaymentSerializer
    filterset_fields = ["invoice", "payment_method", "status", "is_test_payment"]
    search_fields = ["transaction_reference", "invoice__invoice_number"]

    def get_queryset(self):
        user = self.request.user
        qs = Payment.objects.select_related("invoice__student", "receipt")
        if (
            user.has_role("parent")
            and not user.has_role("school_admin")
            and not user.has_role("accountant")
            and not user.is_superuser
        ):
            return qs.filter(
                invoice__student_id__in=AuthorizationService.get_parent_student_ids(user)
            )
        return self.get_school_scoped_queryset(qs)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("finance.manage")]
        return [IsAuthenticated(), HasPermission("finance.view")]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payment, _ = FinanceService.record_payment(
            invoice=serializer.validated_data["invoice"],
            amount=serializer.validated_data["amount"],
            payment_method=serializer.validated_data["payment_method"],
            transaction_reference=serializer.validated_data.get("transaction_reference"),
            is_test_payment=serializer.validated_data.get("is_test_payment", True),
            recorded_by=request.user,
            notes=serializer.validated_data.get("notes", ""),
        )
        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)
