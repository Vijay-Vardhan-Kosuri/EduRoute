from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasPermission, SchoolIsolationMixin
from apps.authorization.services import AuthorizationService
from apps.parents.models import (
    ParentAbsenceReport,
    ParentProfile,
    StudentGuardian,
    TransportRequest,
)
from apps.parents.serializers import (
    ParentAbsenceReportSerializer,
    ParentProfileSerializer,
    StudentGuardianSerializer,
    TransportRequestSerializer,
)


class ParentProfileViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = ParentProfileSerializer
    search_fields = ["user__first_name", "user__last_name", "user__email", "user__phone"]
    filterset_fields = ["school"]

    def get_queryset(self):
        user = self.request.user
        qs = ParentProfile.objects.select_related("user", "school").prefetch_related(
            "student_links"
        )
        if user.has_role("parent") and not user.has_role("school_admin") and not user.is_superuser:
            return qs.filter(user=user)
        return self.get_school_scoped_queryset(qs)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("parents.manage")]
        return [IsAuthenticated(), HasPermission("parents.view")]

    def perform_create(self, serializer):
        self.assign_school_on_create(serializer)


class StudentGuardianViewSet(viewsets.ModelViewSet):
    serializer_class = StudentGuardianSerializer
    filterset_fields = ["student", "parent", "relationship", "is_primary", "is_active"]

    def get_queryset(self):
        user = self.request.user
        qs = StudentGuardian.objects.select_related("student", "parent__user")
        if user.is_superuser or user.has_role("super_admin"):
            return qs
        if user.has_role("parent") and not user.has_role("school_admin"):
            return qs.filter(parent__user=user)
        if user.school_id:
            return qs.filter(student__school_id=user.school_id)
        return qs.none()

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), HasPermission("parents.manage")]
        return [IsAuthenticated(), HasPermission("parents.view")]


class ParentAbsenceReportViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = ParentAbsenceReportSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["student", "absence_date", "shift", "acknowledged"]

    def get_queryset(self):
        user = self.request.user
        qs = ParentAbsenceReport.objects.select_related("student", "reported_by")
        if user.has_role("parent") and not user.has_role("school_admin") and not user.is_superuser:
            return qs.filter(student_id__in=AuthorizationService.get_parent_student_ids(user))
        return self.get_school_scoped_queryset(qs)

    def perform_create(self, serializer):
        student = serializer.validated_data["student"]
        serializer.save(reported_by=self.request.user, school=student.school)


class TransportRequestViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = TransportRequestSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["student", "request_type", "status"]

    def get_queryset(self):
        user = self.request.user
        qs = TransportRequest.objects.select_related("student", "requested_by", "reviewed_by")
        if user.has_role("parent") and not user.has_role("school_admin") and not user.is_superuser:
            return qs.filter(student_id__in=AuthorizationService.get_parent_student_ids(user))
        return self.get_school_scoped_queryset(qs)

    def perform_create(self, serializer):
        student = serializer.validated_data["student"]
        serializer.save(requested_by=self.request.user, school=student.school)

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticated, HasPermission("allocations.manage")],
    )
    def review(self, request, pk=None):
        req = self.get_object()
        new_status = request.data.get("status")
        if new_status not in (TransportRequest.Status.APPROVED, TransportRequest.Status.REJECTED):
            return Response(
                {"detail": "Status must be 'approved' or 'rejected'."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        req.status = new_status
        req.review_notes = request.data.get("review_notes", "")
        req.reviewed_by = request.user
        req.save(update_fields=["status", "review_notes", "reviewed_by", "updated_at"])
        return Response(TransportRequestSerializer(req).data)
