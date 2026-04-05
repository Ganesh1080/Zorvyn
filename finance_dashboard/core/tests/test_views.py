"""
Tests for API views.
"""

import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from django.contrib.auth.models import User

from core.models import Role, UserProfile, FinancialRecord

pytestmark = pytest.mark.django_db


def _results(response):
    data = response.data
    if isinstance(data, dict) and 'results' in data:
        return data['results']
    return data


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def all_roles(db):
    roles = []
    for name, desc in [
        (Role.RoleType.VIEWER, 'Viewer'),
        (Role.RoleType.ANALYST, 'Analyst'),
        (Role.RoleType.ADMIN, 'Admin'),
    ]:
        r, _ = Role.objects.get_or_create(name=name, defaults={'description': desc})
        roles.append(r)
    return roles


@pytest.fixture
def role_viewer(all_roles):
    return Role.objects.get(name=Role.RoleType.VIEWER)


@pytest.fixture
def role_analyst(all_roles):
    return Role.objects.get(name=Role.RoleType.ANALYST)


@pytest.fixture
def role_admin(all_roles):
    return Role.objects.get(name=Role.RoleType.ADMIN)


@pytest.fixture
def user_viewer(role_viewer):
    user = User.objects.create_user(
        username='viewer',
        email='viewer@example.com',
        password='viewer123',
    )
    UserProfile.objects.create(user=user, role=role_viewer, is_active=True)
    return user


@pytest.fixture
def user_analyst(role_analyst):
    user = User.objects.create_user(
        username='analyst',
        email='analyst@example.com',
        password='analyst123',
    )
    UserProfile.objects.create(user=user, role=role_analyst, is_active=True)
    return user


@pytest.fixture
def user_admin(role_admin):
    user = User.objects.create_user(
        username='admin',
        email='admin@example.com',
        password='admin123',
        is_staff=True,
        is_superuser=True,
    )
    UserProfile.objects.create(user=user, role=role_admin, is_active=True)
    return user


@pytest.fixture
def financial_records(user_admin):
    return [
        FinancialRecord.objects.create(
            amount=5000.00,
            type=FinancialRecord.RecordType.INCOME,
            category='Salary',
            date='2024-01-15',
            description='Monthly salary',
            created_by=user_admin,
        ),
        FinancialRecord.objects.create(
            amount=1500.00,
            type=FinancialRecord.RecordType.EXPENSE,
            category='Rent',
            date='2024-01-10',
            description='Monthly rent',
            created_by=user_admin,
        ),
        FinancialRecord.objects.create(
            amount=300.00,
            type=FinancialRecord.RecordType.EXPENSE,
            category='Food',
            date='2024-01-20',
            description='Groceries',
            created_by=user_admin,
        ),
    ]


class TestRoleViewSet:
    def test_list_roles(self, api_client, user_viewer, all_roles):
        api_client.force_authenticate(user=user_viewer)
        url = reverse('role-list')
        response = api_client.get(url)
        assert response.status_code == 200
        assert len(_results(response)) == 3

    def test_roles_read_only(self, api_client, user_viewer, all_roles):
        api_client.force_authenticate(user=user_viewer)
        url = reverse('role-list')
        response = api_client.post(url, {'name': 'test', 'description': 'test'})
        assert response.status_code in (403, 405)


class TestUserViewSet:
    def test_list_users_admin_only(self, api_client, user_admin, user_viewer):
        api_client.force_authenticate(user=user_admin)
        r = api_client.get(reverse('user-list'))
        assert r.status_code == 200
        api_client.force_authenticate(user=user_viewer)
        r2 = api_client.get(reverse('user-list'))
        assert r2.status_code == 403

    def test_retrieve_self(self, api_client, user_viewer):
        api_client.force_authenticate(user=user_viewer)
        url = reverse('user-detail', args=[user_viewer.pk])
        r = api_client.get(url)
        assert r.status_code == 200
        assert r.data['username'] == 'viewer'

    def test_admin_create_user(self, api_client, user_admin, all_roles):
        api_client.force_authenticate(user=user_admin)
        url = reverse('user-list')
        payload = {
            'username': 'newstaff',
            'password': 'longenough',
            'email': 'new@example.com',
            'role': 'analyst',
        }
        r = api_client.post(url, payload, format='json')
        assert r.status_code == 201
        assert r.data['username'] == 'newstaff'
        assert UserProfile.objects.filter(user__username='newstaff').exists()


class TestUserProfileViewSet:
    def test_admin_can_patch_role(self, api_client, user_admin, user_viewer, role_analyst):
        api_client.force_authenticate(user=user_admin)
        prof = user_viewer.profile
        url = reverse('userprofile-detail', args=[prof.pk])
        r = api_client.patch(
            url, {'role': role_analyst.pk, 'is_active': True}, format='json'
        )
        assert r.status_code == 200
        prof.refresh_from_db()
        assert prof.role_id == role_analyst.pk


class TestFinancialRecordViewSet:
    def test_list_records_viewer(self, api_client, user_viewer, financial_records):
        api_client.force_authenticate(user=user_viewer)
        response = api_client.get(reverse('financialrecord-list'))
        assert response.status_code == 200
        assert len(_results(response)) == 3

    def test_list_records_analyst(self, api_client, user_analyst, financial_records):
        api_client.force_authenticate(user=user_analyst)
        response = api_client.get(reverse('financialrecord-list'))
        assert response.status_code == 200
        assert len(_results(response)) == 0

    def test_create_record_admin(self, api_client, user_admin):
        api_client.force_authenticate(user=user_admin)
        url = reverse('financialrecord-list')
        data = {
            'amount': 2000.00,
            'type': FinancialRecord.RecordType.INCOME,
            'category': 'Bonus',
            'date': '2024-02-01',
            'description': 'Yearly bonus',
        }
        response = api_client.post(url, data, format='json')
        assert response.status_code == 201
        assert response.data['amount'] == '2000.00'
        assert response.data['category'] == 'Bonus'

    def test_create_record_analyst_forbidden(self, api_client, user_analyst):
        api_client.force_authenticate(user=user_analyst)
        url = reverse('financialrecord-list')
        data = {
            'amount': 1000.00,
            'type': FinancialRecord.RecordType.INCOME,
            'category': 'Gift',
            'date': '2024-02-01',
        }
        response = api_client.post(url, data, format='json')
        assert response.status_code == 403

    def test_delete_record_admin_soft(self, api_client, user_admin, financial_records):
        api_client.force_authenticate(user=user_admin)
        record_id = financial_records[0].id
        url = reverse('financialrecord-detail', args=[record_id])
        response = api_client.delete(url)
        assert response.status_code == 204
        record = FinancialRecord.objects.get(id=record_id)
        assert record.is_deleted is True

    def test_filter_by_type(self, api_client, user_viewer, financial_records):
        api_client.force_authenticate(user=user_viewer)
        url = reverse('financialrecord-list') + '?type=income'
        response = api_client.get(url)
        assert response.status_code == 200
        rows = _results(response)
        assert len(rows) == 1
        assert rows[0]['type'] == FinancialRecord.RecordType.INCOME

    def test_search_by_category(self, api_client, user_viewer, financial_records):
        api_client.force_authenticate(user=user_viewer)
        url = reverse('financialrecord-list') + '?search=Salary'
        response = api_client.get(url)
        assert response.status_code == 200
        rows = _results(response)
        assert len(rows) == 1
        assert rows[0]['category'] == 'Salary'

    def test_summary_endpoint(self, api_client, user_viewer, financial_records):
        api_client.force_authenticate(user=user_viewer)
        url = reverse('financialrecord-summary')
        response = api_client.get(url)
        assert response.status_code == 200
        data = response.data
        assert 'total_income' in data
        assert 'total_expense' in data
        assert 'net_balance' in data
        assert 'category_totals' in data
        assert 'recent_activity' in data
        assert 'monthly_trend' in data
        assert 'weekly_trend' in data


class TestDashboardSummaryViewSet:
    def test_dashboard_summary(self, api_client, user_viewer, financial_records):
        api_client.force_authenticate(user=user_viewer)
        url = reverse('dashboard-list')
        response = api_client.get(url)
        assert response.status_code == 200
        data = response.data
        assert 'role' in data
        assert 'total_income' in data
        assert 'total_expense' in data
        assert 'net_balance' in data
        assert 'category_totals' in data
        assert 'recent_activity_count' in data
        assert 'type_counts' in data
        assert 'monthly_trend' in data
        assert 'weekly_trend' in data

    def test_dashboard_requires_auth(self, api_client):
        url = reverse('dashboard-list')
        response = api_client.get(url)
        assert response.status_code == 403
