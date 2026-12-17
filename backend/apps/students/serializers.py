from rest_framework import serializers

from apps.students.models import Student, StudentMedicalNote


class StudentMedicalNoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentMedicalNote
        fields = [
            "id",
            "student",
            "blood_group",
            "allergies",
            "medical_conditions",
            "medications",
            "safety_instructions",
            "updated_at",
        ]
        read_only_fields = ["id", "updated_at"]


class StudentSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    school_name = serializers.CharField(source="school.name", read_only=True)
    active_allocation = serializers.SerializerMethodField()
    guardians = serializers.SerializerMethodField()

    class Meta:
        model = Student
        fields = [
            "id",
            "school",
            "school_name",
            "academic_year",
            "admission_number",
            "first_name",
            "last_name",
            "full_name",
            "date_of_birth",
            "gender",
            "class_name",
            "section",
            "roll_number",
            "pickup_address",
            "dropoff_address",
            "emergency_contact_name",
            "emergency_contact_phone",
            "transport_eligible",
            "transport_status",
            "notes",
            "active_allocation",
            "guardians",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
        extra_kwargs = {"school": {"required": False}}

    def get_active_allocation(self, obj):
        alloc = (
            obj.allocations.filter(is_active=True, is_deleted=False)
            .select_related("route", "pickup_stop", "dropoff_stop")
            .first()
        )
        if not alloc:
            return None
        return {
            "id": str(alloc.id),
            "route_id": str(alloc.route_id),
            "route_name": alloc.route.name,
            "route_code": alloc.route.code,
            "pickup_stop_name": alloc.pickup_stop.name if alloc.pickup_stop else None,
            "dropoff_stop_name": alloc.dropoff_stop.name if alloc.dropoff_stop else None,
            "seat_number": alloc.seat_number,
        }

    def get_guardians(self, obj):
        links = obj.guardian_links.filter(is_active=True).select_related("parent__user")
        return [
            {
                "id": str(link.parent_id),
                "name": link.parent.user.full_name,
                "email": link.parent.user.email,
                "phone": link.parent.user.phone,
                "relationship": link.relationship,
                "is_primary": link.is_primary,
            }
            for link in links
        ]
