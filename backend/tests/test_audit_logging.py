"""Tests for audit log redaction and sensitive-field protection."""

import pytest

from apps.audit.services import AuditService


@pytest.mark.django_db
def test_audit_service_redacts_sensitive_keys(school_admin):
    entry = AuditService.log(
        actor=school_admin,
        action="test.sensitive",
        resource_type="user",
        resource_id=str(school_admin.id),
        details={
            "email": "safe@test.local",
            "password": "super-secret-password",
            "token": "jwt-token-value",
            "nested": {"card_number": "4111-1111-1111-1111", "ok": True},
        },
    )
    assert entry is not None
    assert entry.details["email"] == "safe@test.local"
    assert entry.details["password"] == "[REDACTED]"
    assert entry.details["token"] == "[REDACTED]"
    assert entry.details["nested"]["card_number"] == "[REDACTED]"
    assert entry.details["nested"]["ok"] is True
