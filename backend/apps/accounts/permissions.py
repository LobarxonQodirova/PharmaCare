"""Custom permissions for PharmaCare role-based access control."""

from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Allow access only to admin users."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and (request.user.is_admin_user or request.user.is_superuser)
        )


class IsPharmacist(BasePermission):
    """Allow access only to pharmacists."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.is_pharmacist
        )


class IsPharmacistOrAdmin(BasePermission):
    """Allow access to pharmacists and admin users."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and (
                request.user.is_pharmacist
                or request.user.is_admin_user
                or request.user.is_superuser
            )
        )


class IsCashier(BasePermission):
    """Allow access only to cashiers."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.is_cashier
        )


class IsCashierOrAbove(BasePermission):
    """Allow access to cashiers, pharmacists, and admins."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and (
                request.user.is_cashier
                or request.user.is_pharmacist
                or request.user.is_admin_user
                or request.user.is_superuser
            )
        )


class IsTechnicianOrAbove(BasePermission):
    """Allow access to technicians, pharmacists, and admins."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and (
                request.user.is_technician
                or request.user.is_pharmacist
                or request.user.is_admin_user
                or request.user.is_superuser
            )
        )


class IsOwnerOrAdmin(BasePermission):
    """Allow access to the object owner or admin users."""

    def has_object_permission(self, request, view, obj):
        if request.user.is_admin_user or request.user.is_superuser:
            return True
        if hasattr(obj, "user"):
            return obj.user == request.user
        if hasattr(obj, "created_by"):
            return obj.created_by == request.user
        return False


class ReadOnly(BasePermission):
    """Allow read-only access for any authenticated user."""

    def has_permission(self, request, view):
        return request.method in ("GET", "HEAD", "OPTIONS")
