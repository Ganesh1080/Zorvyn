"""
Admin configuration for the finance dashboard core app.
"""

from django.contrib import admin
from .models import Role, UserProfile, FinancialRecord


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    """Admin configuration for Role model."""
    list_display = ['name', 'description', 'created_at', 'updated_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Admin configuration for UserProfile model."""
    list_display = ['user', 'role', 'is_active', 'created_at', 'updated_at']
    list_filter = ['role', 'is_active']
    search_fields = ['user__username', 'role__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(FinancialRecord)
class FinancialRecordAdmin(admin.ModelAdmin):
    """Admin configuration for FinancialRecord model."""
    list_display = [
        'amount', 'type', 'category', 'date', 'description',
        'created_by', 'created_at', 'updated_at', 'is_deleted'
    ]
    list_filter = ['type', 'category', 'date', 'created_by__username', 'is_deleted']
    search_fields = ['category', 'description', 'created_by__username']
    readonly_fields = ['created_at', 'updated_at']
    actions = ['soft_delete']

    @admin.action(description='Soft delete selected records')
    def soft_delete(self, request, queryset):
        """Admin action to soft delete selected financial records."""
        queryset.update(is_deleted=True, updated_at=django.utils.timezone.now())


import django.utils.timezone