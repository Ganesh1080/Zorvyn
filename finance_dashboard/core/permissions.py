"""
Custom permission classes for role-based access control.
"""

from rest_framework.permissions import BasePermission

from .auth_utils import get_user_profile
from .models import Role


class IsActiveAccount(BasePermission):
    """
    User must be authenticated, Django user active, have a profile, and profile active.
    """

    message = 'Account is inactive or has no assigned role profile.'

    def has_permission(self, request, view):
        user = request.user
        if not user.is_authenticated:
            return False
        if not user.is_active:
            return False
        profile = get_user_profile(user)
        if profile is None:
            return False
        return profile.is_active


class IsViewer(BasePermission):
    """Allow access only to users with the 'viewer' role."""

    def has_permission(self, request, view):
        profile = get_user_profile(request.user)
        return bool(profile and profile.is_viewer)


class IsAnalyst(BasePermission):
    """Allow access only to users with the 'analyst' role."""

    def has_permission(self, request, view):
        profile = get_user_profile(request.user)
        return bool(profile and profile.is_analyst)


class IsAdmin(BasePermission):
    """Allow access only to users with the 'admin' role."""

    def has_permission(self, request, view):
        profile = get_user_profile(request.user)
        return bool(profile and profile.is_admin)


class IsAdminOrSelf(BasePermission):
    """Admins may access any user; others only their own user object."""

    def has_permission(self, request, view):
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        profile = get_user_profile(request.user)
        if profile and profile.role.name == Role.RoleType.ADMIN:
            return True
        return obj.pk == request.user.pk


class IsAdminOrProfileOwner(BasePermission):
    """Admins may access any profile; others only their own profile."""

    def has_permission(self, request, view):
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        profile = get_user_profile(request.user)
        if profile and profile.role.name == Role.RoleType.ADMIN:
            return True
        return obj.user_id == request.user.id
