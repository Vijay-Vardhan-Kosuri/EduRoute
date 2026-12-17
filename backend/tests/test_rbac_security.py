"""RBAC, parent-child isolation, driver restrictions, and cross-school isolation tests."""

import pytest

from apps.students.models import Student


@pytest.mark.django_db
def test_parent_cannot_view_other_parents_child(auth_as, parent1_user, student1, student2):
    client = auth_as(parent1_user)
    res = client.get("/api/v1/students/")
    assert res.status_code == 200
    ids = [r["id"] for r in res.data["results"]]
    assert str(student1.id) in ids
    assert str(student2.id) not in ids

    direct = client.get(f"/api/v1/students/{student2.id}/")
    assert direct.status_code == 404


@pytest.mark.django_db
def test_driver_cannot_access_finance_reports(auth_as, driver_user):
    client = auth_as(driver_user)
    assert client.get("/api/v1/finance/invoices/").status_code == 403
    assert client.get("/api/v1/reports/finance-summary/").status_code == 403


@pytest.mark.django_db
def test_school_admin_cannot_access_super_admin_endpoints(auth_as, school_admin):
    client = auth_as(school_admin)
    assert client.get("/api/v1/schools/system-settings/").status_code == 403
    assert client.post("/api/v1/schools/", {"code": "NEW", "name": "Nope"}).status_code == 403


@pytest.mark.django_db
def test_cross_school_data_isolation(auth_as, school_admin, other_school):
    other_student = Student.objects.create(
        school=other_school,
        admission_number="OTHER-01",
        first_name="Ghost",
        last_name="Student",
        class_name="Grade 9",
    )
    client = auth_as(school_admin)
    res = client.get("/api/v1/students/")
    ids = [r["id"] for r in res.data["results"]]
    assert str(other_student.id) not in ids


@pytest.mark.django_db
def test_super_admin_can_view_all_schools(auth_as, super_admin, school, other_school):
    client = auth_as(super_admin)
    res = client.get("/api/v1/schools/")
    assert res.status_code == 200
    codes = {s["code"] for s in res.data["results"]}
    assert school.code in codes
    assert other_school.code in codes
