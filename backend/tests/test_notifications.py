"""Tests for notifications inbox, mark-read, and dev-mode SMS/WebPush logging."""

import pytest

from apps.notifications.models import Notification
from apps.notifications.services import NotificationService


@pytest.mark.django_db
def test_notification_dev_log_channel(parent1_user):
    n = NotificationService.send(
        recipient=parent1_user,
        event_type="trip.delayed",
        title="Bus Delayed",
        message="Route TR-01 delayed by 10 minutes.",
        channel=Notification.Channel.SMS,
    )
    assert n.status == Notification.Status.DEV_LOGGED


@pytest.mark.django_db
def test_notification_mark_read_and_unread_count(auth_as, parent1_user, parent2_user):
    n1 = NotificationService.send(
        recipient=parent1_user,
        event_type="attendance.boarded",
        title="Boarded",
        message="Student boarded bus.",
    )
    NotificationService.send(
        recipient=parent2_user,
        event_type="attendance.boarded",
        title="Other Parent Alert",
        message="Private message.",
    )
    client = auth_as(parent1_user)
    count = client.get("/api/v1/notifications/unread-count/")
    assert count.status_code == 200
    assert count.data["unread_count"] == 1

    # Parent1 cannot read parent2's notification
    list_res = client.get("/api/v1/notifications/")
    assert len(list_res.data["results"]) == 1

    mark = client.post(f"/api/v1/notifications/{n1.id}/mark-read/")
    assert mark.status_code == 200
    assert mark.data["is_read"] is True

    after = client.get("/api/v1/notifications/unread-count/")
    assert after.data["unread_count"] == 0
