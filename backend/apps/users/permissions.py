"""Role-based DRF permissions. Roles: admin > steward > viewer."""
from rest_framework.permissions import SAFE_METHODS, BasePermission


def _role(user):
    return getattr(user, "role", "viewer")


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and
                    _role(request.user) == "admin")


class IsStewardOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and
                    _role(request.user) in ("admin", "steward"))


class ReadOnlyOrSteward(BasePermission):
    """Any authenticated user can read; only steward/admin can write."""

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return True
        return _role(request.user) in ("admin", "steward")
