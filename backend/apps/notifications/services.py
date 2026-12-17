"""Notification delivery service with dev-mode logging for unconfigured providers."""

import logging

from apps.notifications.models import Notification

logger = logging.getLogger("apps.notifications")


class NotificationService:
    @staticmethod
    def send(
        *,
        recipient,
        event_type: str,
        title: str,
        message: str,
        channel: str = Notification.Channel.IN_APP,
        school=None,
        metadata: dict | None = None,
    ) -> Notification:
        status = Notification.Status.DELIVERED
        if channel in (Notification.Channel.SMS, Notification.Channel.WEB_PUSH):
            logger.info("[DEV_LOG %s] To=%s Title=%s", channel, recipient.email, title)
            status = Notification.Status.DEV_LOGGED
        return Notification.objects.create(
            recipient=recipient,
            school=school or recipient.school,
            event_type=event_type,
            channel=channel,
            title=title,
            message=message,
            status=status,
            metadata=metadata or {},
        )

    @staticmethod
    def notify_student_parents(
        *, student, event_type: str, title: str, message: str, metadata: dict | None = None
    ) -> int:
        from apps.parents.models import StudentGuardian

        links = StudentGuardian.objects.filter(student=student, is_active=True).select_related(
            "parent__user"
        )
        count = 0
        for link in links:
            NotificationService.send(
                recipient=link.parent.user,
                event_type=event_type,
                title=title,
                message=message,
                school=student.school,
                metadata=metadata or {"student_id": str(student.id)},
            )
            count += 1
        return count

    @staticmethod
    def notify_route_parents(*, route, event_type: str, title: str, message: str) -> int:
        from apps.allocations.models import StudentAllocation

        allocs = StudentAllocation.objects.filter(
            route=route, is_active=True, is_deleted=False
        ).select_related("student")
        total = 0
        for alloc in allocs:
            total += NotificationService.notify_student_parents(
                student=alloc.student,
                event_type=event_type,
                title=title,
                message=message,
                metadata={"route_id": str(route.id)},
            )
        return total
