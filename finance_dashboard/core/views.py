"""
Views for the finance dashboard core models.
"""

from datetime import datetime, timedelta

from django.contrib.auth.models import User
from django.db.models import Sum, Q, Count
from django.db.models.functions import TruncMonth, TruncWeek
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from .auth_utils import get_user_profile
from .models import Role, UserProfile, FinancialRecord
from .permissions import (
    IsActiveAccount,
    IsAdmin,
    IsAdminOrSelf,
    IsAdminOrProfileOwner,
)
from .serializers import (
    RoleSerializer,
    UserProfileSerializer,
    UserProfileUpdateSerializer,
    UserSerializer,
    UserCreateSerializer,
    UserUpdateSerializer,
    FinancialRecordSerializer,
)


class RoleViewSet(viewsets.ReadOnlyModelViewSet):
    """List and retrieve roles (read-only)."""

    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsActiveAccount]


class UserProfileViewSet(viewsets.ModelViewSet):
    """
    User profiles: admins list all and may PATCH role / active status.
    Non-admins may retrieve only their own profile.
    """

    queryset = UserProfile.objects.select_related('role', 'user').all()
    http_method_names = ['get', 'head', 'options', 'patch']
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['role__name']
    permission_classes = [IsActiveAccount]

    def get_permissions(self):
        if self.action == 'list':
            return [IsActiveAccount(), IsAdmin()]
        if self.action == 'retrieve':
            return [IsActiveAccount(), IsAdminOrProfileOwner()]
        if self.action == 'partial_update':
            return [IsActiveAccount(), IsAdmin()]
        return [IsActiveAccount()]

    def get_serializer_class(self):
        if self.action == 'partial_update':
            return UserProfileUpdateSerializer
        return UserProfileSerializer

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        instance.refresh_from_db()
        return Response(
            UserProfileSerializer(instance, context={'request': request}).data
        )


class UserViewSet(viewsets.ModelViewSet):
    """
    Users: admins create users (with role), update fields, delete users, and list all.
    Non-admins may retrieve only their own user object.
    """

    queryset = User.objects.all().select_related('profile__role').order_by('id')
    permission_classes = [IsActiveAccount]

    def get_permissions(self):
        if self.action in ['list', 'create']:
            return [IsActiveAccount(), IsAdmin()]
        if self.action == 'retrieve':
            return [IsActiveAccount(), IsAdminOrSelf()]
        if self.action in ['update', 'partial_update', 'destroy']:
            return [IsActiveAccount(), IsAdmin()]
        return [IsActiveAccount()]

    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        if self.action in ['update', 'partial_update']:
            return UserUpdateSerializer
        return UserSerializer

    def perform_destroy(self, instance):
        if instance.pk == self.request.user.pk:
            raise ValidationError({'detail': 'You cannot delete your own account.'})
        instance.delete()

    def perform_create(self, serializer):
        serializer.save()

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        serializer.instance.refresh_from_db()
        return Response(
            UserSerializer(serializer.instance, context={'request': request}).data
        )

    def partial_update(self, request, *args, **kwargs):
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        user = serializer.instance
        output = UserSerializer(user, context={'request': request})
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)


class FinancialRecordViewSet(viewsets.ModelViewSet):
    """CRUD for financial records with role-based visibility and soft delete."""

    queryset = FinancialRecord.objects.filter(is_deleted=False).select_related(
        'created_by__profile__role'
    )
    serializer_class = FinancialRecordSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['type', 'category', 'date']
    search_fields = ['category', 'description']
    ordering_fields = ['date', 'amount', 'type']
    ordering = ['-date']
    permission_classes = [IsActiveAccount]

    def get_queryset(self):
        profile = get_user_profile(self.request.user)
        if not profile:
            return FinancialRecord.objects.none()

        queryset = FinancialRecord.objects.filter(is_deleted=False).select_related(
            'created_by__profile__role'
        )
        role_name = profile.role.name

        if role_name == Role.RoleType.ANALYST:
            queryset = queryset.filter(created_by=self.request.user)
        return queryset

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'summary']:
            return [IsActiveAccount()]
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsActiveAccount(), IsAdmin()]
        return [IsActiveAccount()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def perform_destroy(self, instance):
        instance.soft_delete()

    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Aggregated summary for the current user's visible records."""
        profile = get_user_profile(request.user)
        if not profile:
            raise PermissionDenied('No profile for this user.')
        role = profile.role.name
        records_qs = self.get_queryset()

        total_income = records_qs.filter(
            type=FinancialRecord.RecordType.INCOME
        ).aggregate(total=Sum('amount'))['total'] or 0

        total_expense = records_qs.filter(
            type=FinancialRecord.RecordType.EXPENSE
        ).aggregate(total=Sum('amount'))['total'] or 0

        net_balance = total_income - total_expense

        category_totals = records_qs.values('category').annotate(
            total=Sum('amount')
        ).order_by('-total')

        recent_activity = records_qs.order_by('-date', '-created_at')[:5]

        monthly_data = records_qs.annotate(
            month=TruncMonth('date')
        ).values('month').annotate(
            income=Sum('amount', filter=Q(type=FinancialRecord.RecordType.INCOME)),
            expense=Sum('amount', filter=Q(type=FinancialRecord.RecordType.EXPENSE)),
        ).order_by('month')[:12]

        weekly_data = records_qs.annotate(
            week=TruncWeek('date')
        ).values('week').annotate(
            total=Sum('amount'),
        ).order_by('week')[:12]

        return Response({
            'role': role,
            'total_income': float(total_income),
            'total_expense': float(total_expense),
            'net_balance': float(net_balance),
            'category_totals': [
                {'category': item['category'], 'total': float(item['total'])}
                for item in category_totals
            ],
            'recent_activity': FinancialRecordSerializer(recent_activity, many=True).data,
            'monthly_trend': [
                {
                    'month': item['month'].isoformat() if item['month'] else None,
                    'income': float(item['income'] or 0),
                    'expense': float(item['expense'] or 0),
                }
                for item in monthly_data
            ],
            'weekly_trend': [
                {
                    'week': item['week'].isoformat() if item['week'] else None,
                    'total': float(item['total'] or 0),
                }
                for item in weekly_data
            ],
        })


class DashboardSummaryViewSet(viewsets.ViewSet):
    """Dashboard aggregates for the authenticated user's visibility scope."""

    permission_classes = [IsActiveAccount]

    def list(self, request):
        profile = get_user_profile(request.user)
        if not profile:
            raise PermissionDenied('No profile for this user.')
        role = profile.role.name

        records_qs = FinancialRecord.objects.filter(is_deleted=False)
        if role == Role.RoleType.ANALYST:
            records_qs = records_qs.filter(created_by=request.user)

        total_income = records_qs.filter(
            type=FinancialRecord.RecordType.INCOME
        ).aggregate(total=Sum('amount'))['total'] or 0

        total_expense = records_qs.filter(
            type=FinancialRecord.RecordType.EXPENSE
        ).aggregate(total=Sum('amount'))['total'] or 0

        net_balance = total_income - total_expense

        category_totals_qs = records_qs.values('category').annotate(
            category_total=Sum('amount')
        )
        category_totals = {
            item['category']: float(item['category_total'])
            for item in category_totals_qs
        }

        recent_days = records_qs.filter(
            date__gte=datetime.now().date() - timedelta(days=7)
        ).count()

        type_counts = records_qs.values('type').annotate(count=Count('id'))

        monthly_data = records_qs.annotate(
            month=TruncMonth('date')
        ).values('month').annotate(
            total=Sum('amount')
        ).order_by('month')[:12]

        weekly_data = records_qs.annotate(
            week=TruncWeek('date')
        ).values('week').annotate(
            total=Sum('amount')
        ).order_by('week')[:12]

        return Response({
            'role': role,
            'total_income': float(total_income),
            'total_expense': float(total_expense),
            'net_balance': float(net_balance),
            'category_totals': category_totals,
            'recent_activity_count': recent_days,
            'type_counts': {item['type']: item['count'] for item in type_counts},
            'monthly_trend': [
                {
                    'month': item['month'].isoformat() if item['month'] else None,
                    'total': float(item['total'] or 0),
                }
                for item in monthly_data
            ],
            'weekly_trend': [
                {
                    'week': item['week'].isoformat() if item['week'] else None,
                    'total': float(item['total'] or 0),
                }
                for item in weekly_data
            ],
        })
