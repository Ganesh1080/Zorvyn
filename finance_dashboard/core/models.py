"""
Core models for finance dashboard.
"""

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator


class Role(models.Model):
    """Role model defining user roles in the system."""
    class RoleType(models.TextChoices):
        VIEWER = 'viewer', 'Viewer'
        ANALYST = 'analyst', 'Analyst'
        ADMIN = 'admin', 'Admin'

    name = models.CharField(
        max_length=20,
        choices=RoleType.choices,
        unique=True,
        help_text="Role type: viewer, analyst, or admin"
    )
    description = models.TextField(
        blank=True,
        help_text="Description of what this role can do"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Role'
        verbose_name_plural = 'Roles'

    def __str__(self):
        return self.get_name_display()


class UserProfile(models.Model):
    """
    User profile extending Django's User model with role-based permissions.
    Each user has exactly one profile.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        help_text="The Django auth user"
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        related_name='user_profiles',
        help_text="The role assigned to this user"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this user is currently active"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['user__username']
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'

    def __str__(self):
        return f"{self.user.username} - {self.role.name}"

    @property
    def is_viewer(self):
        return self.role.name == Role.RoleType.VIEWER

    @property
    def is_analyst(self):
        return self.role.name == Role.RoleType.ANALYST

    @property
    def is_admin(self):
        return self.role.name == Role.RoleType.ADMIN


class FinancialRecord(models.Model):
    """Financial record representing income or expense entries."""
    class RecordType(models.TextChoices):
        INCOME = 'income', 'Income'
        EXPENSE = 'expense', 'Expense'

    amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Positive amount value"
    )
    type = models.CharField(
        max_length=10,
        choices=RecordType.choices,
        help_text="Type: income or expense"
    )
    category = models.CharField(
        max_length=100,
        help_text="Category of the record (e.g., Salary, Rent, Food)"
    )
    date = models.DateField(
        help_text="Date of the transaction"
    )
    description = models.TextField(
        blank=True,
        help_text="Optional description/notes"
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='financial_records',
        help_text="User who created this record"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(
        default=False,
        help_text="Soft delete flag"
    )

    class Meta:
        ordering = ['-date', '-created_at']
        verbose_name = 'Financial Record'
        verbose_name_plural = 'Financial Records'
        indexes = [
            models.Index(fields=['date']),
            models.Index(fields=['type']),
            models.Index(fields=['category']),
            models.Index(fields=['created_by']),
            models.Index(fields=['is_deleted']),
        ]

    def __str__(self):
        return f"{self.type} - {self.amount} ({self.category})"

    def soft_delete(self):
        """Mark record as deleted without removing from database."""
        self.is_deleted = True
        self.save(update_fields=['is_deleted', 'updated_at'])