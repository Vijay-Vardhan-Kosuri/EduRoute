"""Middleware that records mutating API requests in the audit trail."""

from apps.audit.services import AuditService

AUDITED_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
IGNORED_PREFIXES = ("/api/v1/tracking/ingest", "/api/v1/auth/refresh", "/api/v1/auth/login")


class RequestAuditMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if (
            request.method in AUDITED_METHODS
            and request.path.startswith("/api/v1/")
            and not request.path.startswith(IGNORED_PREFIXES)
            and hasattr(request, "user")
            and request.user.is_authenticated
            and response.status_code < 500
        ):
            parts = [p for p in request.path.split("/") if p]
            resource_type = parts[2] if len(parts) > 2 else "api"
            resource_id = parts[3] if len(parts) > 3 else ""
            AuditService.log(
                actor=request.user,
                action=f"http.{request.method.lower()}",
                resource_type=resource_type,
                resource_id=resource_id,
                status_code=response.status_code,
                details={"path": request.path},
                request=request,
            )
        return response
