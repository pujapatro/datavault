"""Audit middleware — records mutating API requests into AuditLog.

Captures POST / PATCH / PUT / DELETE calls under /api/ together with the
authenticated user and source IP. Read requests are ignored to keep the log
focused on state changes. Failures here never block the request.
"""
import json
import logging

logger = logging.getLogger(__name__)

_TRACKED_METHODS = {"POST", "PATCH", "PUT", "DELETE"}
# Auth endpoints must never have credentials persisted into the audit log.
_SKIP_PATHS = ("/api/auth/login", "/api/auth/refresh")


def _client_ip(request):
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


class AuditLogMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Capture the raw body BEFORE the view/DRF reads the input stream.
        # Once DRF parses request.data the stream is consumed and request.body
        # raises RawPostDataException, so we snapshot it here.
        cached_body = b""
        if request.method in _TRACKED_METHODS and request.path.startswith("/api/"):
            try:
                cached_body = request.body or b""
            except Exception:  # noqa: BLE001
                cached_body = b""
        request._audit_cached_body = cached_body

        response = self.get_response(request)
        try:
            self._maybe_log(request, response)
        except Exception:  # pragma: no cover - logging must never break a request
            logger.exception("Failed to write audit log entry")
        return response

    def _maybe_log(self, request, response):
        if request.method not in _TRACKED_METHODS:
            return
        if not request.path.startswith("/api/"):
            return
        if any(request.path.startswith(p) for p in _SKIP_PATHS):
            return
        # Only log successful or client-error mutations (skip 5xx noise duplication).
        if response.status_code >= 500:
            return

        from apps.users.models import AuditLog

        user = getattr(request, "user", None)
        if user is not None and not getattr(user, "is_authenticated", False):
            user = None

        after_state = None
        if request.method in {"POST", "PATCH", "PUT"}:
            after_state = self._safe_body(request)

        resource_type, resource_id = self._parse_resource(request.path)

        AuditLog.objects.create(
            user=user,
            action=request.method,
            resource_type=resource_type,
            resource_id=resource_id,
            before_state=None,
            after_state=after_state,
            ip_address=_client_ip(request),
        )

    @staticmethod
    def _safe_body(request):
        raw = getattr(request, "_audit_cached_body", b"") or b""
        if not raw:
            return None
        try:
            data = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return {"_raw_length": len(raw)}
        # Redact obvious secrets.
        if isinstance(data, dict):
            for key in list(data.keys()):
                if any(s in key.lower() for s in ("password", "secret", "token", "key")):
                    data[key] = "***redacted***"
        return data

    @staticmethod
    def _parse_resource(path):
        parts = [p for p in path.split("/") if p]
        # path like /api/<resource>/<id>/...
        resource_type = parts[1] if len(parts) > 1 else ""
        resource_id = ""
        for part in parts[2:]:
            if part.isdigit():
                resource_id = part
                break
        return resource_type, resource_id
