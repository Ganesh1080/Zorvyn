"""
Tests for custom permissions.
"""

import pytest

pytestmark = pytest.mark.django_db
from django.contrib.auth.models import AnonymousUser, User
from core.models import Role, UserProfile
from core.permissions import IsViewer, IsAnalyst, IsAdmin


class MockRequest:
    """Mock request object."""
    def __init__(self, user):
        self.user = user


class MockView:
    """Mock view object."""
    pass


@pytest.fixture
def role_viewer(db):
    return Role.objects.create(name=Role.RoleType.VIEWER, description='Viewer')


@pytest.fixture
def role_analyst(db):
    return Role.objects.create(name=Role.RoleType.ANALYST, description='Analyst')


@pytest.fixture
def role_admin(db):
    return Role.objects.create(name=Role.RoleType.ADMIN, description='Admin')


@pytest.fixture
def viewer_user(role_viewer, db):
    user = User.objects.create_user(username='viewer', password='test123')
    UserProfile.objects.create(user=user, role=role_viewer, is_active=True)
    return user


@pytest.fixture
def analyst_user(role_analyst, db):
    user = User.objects.create_user(username='analyst', password='test123')
    UserProfile.objects.create(user=user, role=role_analyst, is_active=True)
    return user


@pytest.fixture
def admin_user(role_admin, db):
    user = User.objects.create_user(username='admin', password='test123')
    UserProfile.objects.create(user=user, role=role_admin, is_active=True)
    return user


class TestIsViewerPermission:
    """Test cases for IsViewer permission."""

    def test_viewer_has_permission(self, viewer_user):
        """Test viewer user has permission."""
        permission = IsViewer()
        assert permission.has_permission(MockRequest(viewer_user), MockView()) is True

    def test_analyst_no_permission(self, analyst_user):
        """Test analyst user does not have viewer permission."""
        permission = IsViewer()
        assert permission.has_permission(MockRequest(analyst_user), MockView()) is False

    def test_admin_no_permission(self, admin_user):
        """Test admin user does not have viewer permission."""
        permission = IsViewer()
        assert permission.has_permission(MockRequest(admin_user), MockView()) is False

    def test_anonymous_no_permission(self):
        """Test anonymous user has no permission."""
        permission = IsViewer()
        assert permission.has_permission(MockRequest(AnonymousUser()), MockView()) is False


class TestIsAnalystPermission:
    """Test cases for IsAnalyst permission."""

    def test_analyst_has_permission(self, analyst_user):
        """Test analyst user has permission."""
        permission = IsAnalyst()
        assert permission.has_permission(MockRequest(analyst_user), MockView()) is True

    def test_viewer_no_permission(self, viewer_user):
        """Test viewer user does not have analyst permission."""
        permission = IsAnalyst()
        assert permission.has_permission(MockRequest(viewer_user), MockView()) is False

    def test_admin_no_permission(self, admin_user):
        """Test admin user does not have analyst permission."""
        permission = IsAnalyst()
        assert permission.has_permission(MockRequest(admin_user), MockView()) is False


class TestIsAdminPermission:
    """Test cases for IsAdmin permission."""

    def test_admin_has_permission(self, admin_user):
        """Test admin user has permission."""
        permission = IsAdmin()
        assert permission.has_permission(MockRequest(admin_user), MockView()) is True

    def test_viewer_no_permission(self, viewer_user):
        """Test viewer user does not have admin permission."""
        permission = IsAdmin()
        assert permission.has_permission(MockRequest(viewer_user), MockView()) is False

    def test_analyst_no_permission(self, analyst_user):
        """Test analyst user does not have admin permission."""
        permission = IsAdmin()
        assert permission.has_permission(MockRequest(analyst_user), MockView()) is False