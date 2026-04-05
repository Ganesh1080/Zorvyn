"""Helpers for resolving the authenticated user's profile."""

from typing import Optional

from django.contrib.auth.models import User

from .models import UserProfile


def get_user_profile(user: User) -> Optional[UserProfile]:
    """Return the user's profile with role, or None if missing."""
    if not user.is_authenticated:
        return None
    return UserProfile.objects.select_related('role').filter(user=user).first()
