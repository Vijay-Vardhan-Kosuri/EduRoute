"""Student and restricted StudentMedicalNote models."""

from django.conf import settings
from django.db import models

from apps.core.models import SchoolScopedModel, TimeStampedModel
from apps.core.validators import validate_phone


class Student(SchoolScopedModel):
    class TransportStatus(models.TextChoices):
        ENROLLED = "enrolled", "Enrolled"
        NOT_ENROLLED = "not_enrolled", "Not Enrolled"
        PENDING = "pending", "Pending Approval"
        SUSPENDED = "suspended", "Suspended"

    class Gender(models.TextChoices):
        MALE = "male", "Male"
        FEMALE = "female", "Female"
        OTHER = "other", "Other"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="student_profile",
    )
    academic_year = models.ForeignKey(
        "schools.AcademicYear",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="students",
    )
    admission_number = models.CharField(max_length=40, db_index=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=16, choices=Gender.choices, blank=True)
    class_name = models.CharField(max_length=32, db_index=True)
    section = models.CharField(max_length=16, blank=True)
    roll_number = models.CharField(max_length=32, blank=True)
    pickup_address = models.TextField(blank=True)
    dropoff_address = models.TextField(blank=True)
    emergency_contact_name = models.CharField(max_length=120, blank=True)
    emergency_contact_phone = models.CharField(
        max_length=30, blank=True, validators=[validate_phone]
    )
    transport_eligible = models.BooleanField(default=True)
    transport_status = models.CharField(
        max_length=20,
        choices=TransportStatus.choices,
        default=TransportStatus.PENDING,
        db_index=True,
    )
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "students"
        unique_together = ("school", "admission_number")
        ordering = ["class_name", "section", "first_name", "last_name"]

    def __str__(self) -> str:
        return f"{self.full_name} ({self.admission_number})"

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()


class StudentMedicalNote(TimeStampedModel):
    student = models.OneToOneField(Student, on_delete=models.CASCADE, related_name="medical_note")
    blood_group = models.CharField(max_length=10, blank=True)
    allergies = models.TextField(blank=True)
    medical_conditions = models.TextField(blank=True)
    medications = models.TextField(blank=True)
    safety_instructions = models.TextField(blank=True)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        db_table = "student_medical_notes"

    def __str__(self) -> str:
        return f"Medical Note - {self.student.admission_number}"
