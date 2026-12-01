from rest_framework.permissions import BasePermission


def role_for(user):
    if user.is_superuser:
        return "admin"
    try:
        return user.profile.role
    except AttributeError:
        return None


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and role_for(request.user) == "admin"
        )


class IsStockOperator(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and role_for(request.user) in {"admin", "technician"}
        )
