"""
Tests for core models.
"""

import pytest

pytestmark = pytest.mark.django_db
from django.contrib.auth.models import User
from core.models import Role, UserProfile, FinancialRecord


@pytest.fixture
def user():
    """Create a test user."""
    return User.objects.create_user(
        username='testuser',
        email='test@example.com',
        password='testpass123'
    )


@pytest.fixture
def role_viewer():
    """Create a viewer role."""
    return Role.objects.create(
        name=Role.RoleType.VIEWER,
        description='Can only view data'
    )


@pytest.fixture
def role_admin():
    """Create an admin role."""
    return Role.objects.create(
        name=Role.RoleType.ADMIN,
        description='Full management access'
    )


@pytest.fixture
def user_profile(user, role_viewer):
    """Create a user profile."""
    return UserProfile.objects.create(
        user=user,
        role=role_viewer,
        is_active=True
    )


@pytest.fixture
def financial_record(user):
    """Create a financial record."""
    return FinancialRecord.objects.create(
        amount=1000.00,
        type=FinancialRecord.RecordType.INCOME,
        category='Salary',
        date='2024-01-15',
        description='Monthly salary',
        created_by=user
    )


class TestRoleModel:
    """Test cases for Role model."""

    def test_role_creation(self, role_viewer):
        """Test role is created correctly."""
        assert role_viewer.name == Role.RoleType.VIEWER
        assert role_viewer.description == 'Can only view data'
        assert str(role_viewer) == 'Viewer'

    def test_role_str_representation(self, role_admin):
        """Test role string representation."""
        assert str(role_admin) == 'Admin'


class TestUserProfileModel:
    """Test cases for UserProfile model."""

    def test_profile_creation(self, user_profile):
        """Test user profile is created correctly."""
        assert user_profile.user.username == 'testuser'
        assert user_profile.role.name == Role.RoleType.VIEWER
        assert user_profile.is_active is True
        assert str(user_profile) == 'testuser - viewer'

    def test_role_properties(self, user, role_viewer, role_admin):
        """Test role property methods."""
        profile_viewer = UserProfile.objects.create(user=user, role=role_viewer)
        assert profile_viewer.is_viewer is True
        assert profile_viewer.is_analyst is False
        assert profile_viewer.is_admin is False

        other = User.objects.create_user(username='otheradmin', password='pass12345')
        profile_admin = UserProfile.objects.create(user=other, role=role_admin)
        assert profile_admin.is_admin is True
        assert profile_admin.is_viewer is False


class TestFinancialRecordModel:
    """Test cases for FinancialRecord model."""

    def test_record_creation(self, financial_record):
        """Test financial record is created correctly."""
        assert financial_record.amount == 1000.00
        assert financial_record.type == FinancialRecord.RecordType.INCOME
        assert financial_record.category == 'Salary'
        assert financial_record.is_deleted is False

    def test_soft_delete(self, financial_record):
        """Test soft delete functionality."""
        assert financial_record.is_deleted is False
        financial_record.soft_delete()
        assert financial_record.is_deleted is True

    def test_str_representation(self, financial_record):
        """Test record string representation."""
        expected = f"{financial_record.type} - {financial_record.amount} ({financial_record.category})"
        assert str(financial_record) == expected

    def test_ordering(self, user):
        """Test record ordering."""
        record1 = FinancialRecord.objects.create(
            amount=500,
            type=FinancialRecord.RecordType.EXPENSE,
            category='Food',
            date='2024-01-10',
            created_by=user
        )
        record2 = FinancialRecord.objects.create(
            amount=1500,
            type=FinancialRecord.RecordType.INCOME,
            category='Salary',
            date='2024-01-15',
            created_by=user
        )
        records = FinancialRecord.objects.all()
        assert records[0] == record2  # Newer first
        assert records[1] == record1