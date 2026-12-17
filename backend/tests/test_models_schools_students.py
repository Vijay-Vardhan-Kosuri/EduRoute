"""Unit tests for School, AcademicYear, Student, and Guardian models."""

from datetime import date

import pytest

from apps.parents.models import ParentProfile, StudentGuardian
from apps.schools.models import AcademicYear, School
from apps.students.models import Student, StudentMedicalNote


@pytest.mark.django_db
def test_school_and_academic_year_creation(school):
    year = AcademicYear.objects.create(
        school=school,
        name="2026-2027",
        start_date=date(2026, 6, 1),
        end_date=date(2027, 4, 15),
        is_current=True,
    )
    assert str(school) == f"{school.name} ({school.code})"
    assert str(year) == f"{school.code} - 2026-2027"
    assert year.is_current is True


@pytest.mark.django_db
def test_school_soft_delete_and_restore(school):
    school_id = school.id
    school.soft_delete()
    assert not School.objects.filter(id=school_id).exists()
    assert School.all_objects.filter(id=school_id, is_deleted=True).exists()
    school.restore()
    assert School.objects.filter(id=school_id).exists()


@pytest.mark.django_db
def test_student_medical_note_and_guardian_link(school, parent1_user):
    student = Student.objects.create(
        school=school,
        admission_number="MED-001",
        first_name="Liam",
        last_name="Patel",
        class_name="Grade 2",
        section="B",
    )
    note = StudentMedicalNote.objects.create(
        student=student,
        blood_group="A+",
        allergies="Dust",
    )
    parent = ParentProfile.objects.create(user=parent1_user, school=school)
    link = StudentGuardian.objects.create(
        student=student,
        parent=parent,
        relationship=StudentGuardian.Relationship.FATHER,
        is_primary=True,
    )
    assert student.full_name == "Liam Patel"
    assert note.blood_group == "A+"
    assert link.is_primary is True
