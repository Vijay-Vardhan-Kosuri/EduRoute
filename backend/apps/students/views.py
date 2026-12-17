import csv
import io

from django.http import HttpResponse
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasPermission, SchoolIsolationMixin
from apps.authorization.services import AuthorizationService
from apps.students.models import Student, StudentMedicalNote
from apps.students.serializers import StudentMedicalNoteSerializer, StudentSerializer


class StudentViewSet(SchoolIsolationMixin, viewsets.ModelViewSet):
    serializer_class = StudentSerializer
    search_fields = ["admission_number", "first_name", "last_name", "class_name", "section"]
    filterset_fields = ["school", "class_name", "section", "transport_status", "transport_eligible"]
    ordering_fields = ["admission_number", "first_name", "class_name", "created_at"]

    def get_queryset(self):
        user = self.request.user
        qs = Student.objects.select_related("school", "academic_year").prefetch_related(
            "allocations__route",
            "allocations__pickup_stop",
            "allocations__dropoff_stop",
            "guardian_links__parent__user",
        )
        if user.is_superuser or user.has_role("super_admin"):
            return qs
        if user.has_role("parent") and not user.has_role("school_admin"):
            child_ids = AuthorizationService.get_parent_student_ids(user)
            return qs.filter(id__in=child_ids)
        if user.has_role("student") and not user.has_role("school_admin"):
            return qs.filter(user=user)
        return self.get_school_scoped_queryset(qs)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "import_csv"):
            return [IsAuthenticated(), HasPermission("students.manage")]
        if self.action == "medical_note":
            return [IsAuthenticated(), HasPermission("students.medical_view")]
        return [IsAuthenticated(), HasPermission("students.view")]

    def perform_create(self, serializer):
        self.assign_school_on_create(serializer)

    def perform_destroy(self, instance):
        instance.soft_delete()

    @action(detail=True, methods=["get", "put", "patch"], url_path="medical-note")
    def medical_note(self, request, pk=None):
        student = self.get_object()
        note, _ = StudentMedicalNote.objects.get_or_create(student=student)
        if request.method == "GET":
            return Response(StudentMedicalNoteSerializer(note).data)
        serializer = StudentMedicalNoteSerializer(note, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save(updated_by=request.user)
        return Response(serializer.data)

    @action(detail=False, methods=["get"], url_path="export-csv")
    def export_csv(self, request):
        qs = self.filter_queryset(self.get_queryset())
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="eduroute_students.csv"'
        writer = csv.writer(response)
        writer.writerow(
            [
                "Admission Number",
                "First Name",
                "Last Name",
                "Class",
                "Section",
                "Transport Status",
                "Pickup Address",
                "Emergency Contact",
                "Emergency Phone",
            ]
        )
        for s in qs:
            writer.writerow(
                [
                    s.admission_number,
                    s.first_name,
                    s.last_name,
                    s.class_name,
                    s.section,
                    s.transport_status,
                    s.pickup_address,
                    s.emergency_contact_name,
                    s.emergency_contact_phone,
                ]
            )
        return response

    @action(detail=False, methods=["post"], url_path="import-csv")
    def import_csv(self, request):
        file_obj = request.FILES.get("file")
        if not file_obj:
            return Response({"detail": "CSV file is required under field 'file'."}, status=400)
        if not request.user.school_id and not request.data.get("school"):
            return Response({"detail": "School context is required for import."}, status=400)
        school_id = request.data.get("school") or request.user.school_id
        decoded = file_obj.read().decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(decoded))
        created, updated, errors = 0, 0, []
        for idx, row in enumerate(reader, start=2):
            adm = (row.get("admission_number") or "").strip()
            if not adm:
                errors.append({"row": idx, "error": "Missing admission_number"})
                continue
            _, is_created = Student.objects.update_or_create(
                school_id=school_id,
                admission_number=adm,
                defaults={
                    "first_name": (row.get("first_name") or "").strip(),
                    "last_name": (row.get("last_name") or "").strip(),
                    "class_name": (row.get("class_name") or "Unassigned").strip(),
                    "section": (row.get("section") or "").strip(),
                    "pickup_address": (row.get("pickup_address") or "").strip(),
                    "emergency_contact_name": (row.get("emergency_contact_name") or "").strip(),
                    "emergency_contact_phone": (row.get("emergency_contact_phone") or "").strip(),
                    "transport_status": Student.TransportStatus.PENDING,
                },
            )
            if is_created:
                created += 1
            else:
                updated += 1
        return Response(
            {"created": created, "updated": updated, "errors": errors},
            status=status.HTTP_200_OK,
        )
