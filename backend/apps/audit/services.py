"""Audit logging service that strips sensitive keys before persisting."""

import logging

from apps.audit.models import AuditLog, LoginActivity

logger = logging.getLogger("apps.audit")

REDACTED_KEYS = {"password", "token", "refresh", "access", "secret", "card_number", "cvv"}


def _sanitize_details(details: dict | None) -> dict:
    if not details or not isinstance(details, dict):
        return {}
    clean = {}
    for k, v in details.items():
        if k.lower() in REDACTED_KEYS:
            clean[k] = "[REDACTED]"
        elif isinstance(v, dict):
            clean[k] = _sanitize_details(v)
        else:
            clean[k] = v
    return clean


class AuditService:
    @staticmethod
    def log(
        *,
        actor=None,
        action: str,
        resource_type: str,
        resource_id: str = "",
        details: dict | None = None,
        school=None,
        request=None,
        status_code: int | None = None,
    ) -> AuditLog | None:
        try:
            ip = None
            ua = ""
            if request is not None:
                ip = request.META.get("REMOTE_ADDR")
                ua = request.META.get("HTTP_USER_AGENT", "")[:512]
            if school is None and actor is not None and hasattr(actor, "school"):
                school = actor.school
            return AuditLog.objects.create(
                actor=actor if (actor and getattr(actor, "is_authenticated", False)) else None,
                school=school,
                action=action,
                resource_type=resource_type,
                resource_id=str(resource_id),
                ip_address=ip,
                user_agent=ua,
                status_code=status_code,
                details=_sanitize_details(details),
            )
        except Exception as exc:
            logger.warning("Failed to write audit log for %s: %s", action, exc)
            return None

    @staticmethod
    def log_login(*, user=None, email: str, success: bool, ip=None, user_agent="", reason=""):
        try:
            return LoginActivity.objects.create(
                user=user,
                email=email.lower().strip() if email else "",
                success=success,
                ip_address=ip,
                user_agent=user_agent[:512],
                failure_reason=reason,
            )
        except Exception as exc:
            logger.warning("Failed to write login activity: %s", exc)
            return None
