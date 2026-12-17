from rest_framework import serializers

from apps.parents.models import (
    ParentAbsenceReport,
    ParentProfile,
    StudentGuardian,
    TransportRequest,
)


class ParentProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.full_name", read_only=True)
    email = serializers.CharField(source="user.email", read_only=True)
    phone = serializers.CharField(source="user.phone", read_only=True)
    children_count = serializers.SerializerMethodField()

    class Meta:
        model = ParentProfile
        fields = [
            "id",
            "school",
            "user",
            "full_name",
            "email",
            "phone",
            "alternate_phone",
            "occupation",
            "address",
            "emergency_contact_name",
            "emergency_contact_phone",
            "children_count",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
        extra_kwargs = {"school": {"required": False}}

    def get_children_count(self, obj) -> int:
        return obj.student_links.filter(is_active=True).count()


class StudentGuardianSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.full_name", read_only=True)
    parent_name = serializers.CharField(source="parent.user.full_name", read_only=True)
    parent_email = serializers.CharField(source="parent.user.email", read_only=True)

    class Meta:
        model = StudentGuardian
        fields = [
            "id",
            "student",
            "student_name",
            "parent",
            "parent_name",
            "parent_email",
            "relationship",
            "is_primary",
            "can_pickup",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class ParentAbsenceReportSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.full_name", read_only=True)
    reported_by_name = serializers.CharField(source="reported_by.full_name", read_only=True)

    class Meta:
        model = ParentAbsenceReport
        fields = [
            "id",
            "school",
            "student",
            "student_name",
            "reported_by",
            "reported_by_name",
            "absence_date",
            "shift",
            "reason",
            "acknowledged",
            "created_at",
        ]
        read_only_fields = ["id", "reported_by", "created_at"]
        extra_kwargs = {"school": {"required": False}}


class TransportRequestSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.full_name", read_only=True)
    requested_by_name = serializers.CharField(source="requested_by.full_name", read_only=True)

    class Meta:
        model = TransportRequest
        fields = [
            "id",
            "school",
            "student",
            "student_name",
            "requested_by",
            "requested_by_name",
            "request_type",
            "status",
            "details",
            "effective_date",
            "review_notes",
            "reviewed_by",
            "created_at",
        ]
        read_only_fields = ["id", "requested_by", "reviewed_by", "created_at"]
        extra_kwargs = {"school": {"required": False}}
