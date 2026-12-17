"""Authentication, JWT lifecycle, and core health endpoint tests."""

import pytest


@pytest.mark.django_db
def test_health_and_metadata(api_client):
    res = api_client.get("/api/v1/health/")
    assert res.status_code == 200
    assert res.data["status"] == "healthy"

    meta = api_client.get("/api/v1/meta/")
    assert meta.status_code == 200
    assert meta.data["name"] == "EduRoute"
    assert meta.data["gps_simulated"] is True


@pytest.mark.django_db
def test_jwt_login_refresh_and_me(api_client, school_admin):
    login = api_client.post(
        "/api/v1/auth/login/",
        {"email": school_admin.email, "password": "TestPassword@123!"},
    )
    assert login.status_code == 200
    assert "access" in login.data
    assert "refresh" in login.data
    assert login.data["user"]["email"] == school_admin.email

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
    me = api_client.get("/api/v1/auth/me/")
    assert me.status_code == 200
    assert "school_admin" in me.data["roles"]

    refreshed = api_client.post("/api/v1/auth/refresh/", {"refresh": login.data["refresh"]})
    assert refreshed.status_code == 200
    assert "access" in refreshed.data


@pytest.mark.django_db
def test_unauthenticated_requests_denied(api_client):
    for url in ("/api/v1/students/", "/api/v1/vehicles/", "/api/v1/finance/invoices/"):
        assert api_client.get(url).status_code == 401
