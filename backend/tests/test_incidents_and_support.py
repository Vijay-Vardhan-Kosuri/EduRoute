"""Tests for incident reporting, emergency parent alerts, and support tickets."""

from datetime import date

import pytest

from apps.allocations.models import StudentAllocation
from apps.notifications.models import Notification


@pytest.mark.django_db
def test_critical_incident_notifies_route_parents(
    auth_as, driver_user, manager, route, vehicle, student1, parent1_user
):
    StudentAllocation.objects.create(
        school=student1.school,
        student=student1,
        route=route,
        effective_from=date.today(),
        is_active=True,
    )
    d_client = auth_as(driver_user)
    res = d_client.post(
        "/api/v1/incidents/",
        {
            "incident_type": "breakdown",
            "severity": "critical",
            "title": "Engine overheating near flyover",
            "description": "Bus stopped safely on shoulder. Requesting backup vehicle.",
            "vehicle": str(vehicle.id),
            "route": str(route.id),
        },
    )
    assert res.status_code == 201
    assert res.data["parents_notified"] is True
    assert Notification.objects.filter(
        recipient=parent1_user, event_type="incident.emergency"
    ).exists()

    m_client = auth_as(manager)
    resolved = m_client.post(
        f"/api/v1/incidents/{res.data['id']}/resolve/",
        {"resolution_notes": "Backup bus dispatched and students safely transferred."},
    )
    assert resolved.status_code == 200
    assert resolved.data["status"] == "resolved"


@pytest.mark.django_db
def test_support_ticket_create_and_resolve(auth_as, parent1_user, manager):
    p_client = auth_as(parent1_user)
    created = p_client.post(
        "/api/v1/support/",
        {
            "subject": "Stop timing query",
            "description": "Can we confirm morning pickup window?",
            "category": "route",
            "priority": "low",
        },
    )
    assert created.status_code == 201
    ticket_id = created.data["id"]

    m_client = auth_as(manager)
    resolved = m_client.post(
        f"/api/v1/support/{ticket_id}/resolve/",
        {"resolution_notes": "Pickup window confirmed as 7:10-7:15 AM."},
    )
    assert resolved.status_code == 200
    assert resolved.data["status"] == "resolved"
