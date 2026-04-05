"""
Serializers for the finance dashboard core models.
"""

from django.contrib.auth.models import User
from rest_framework import serializers

from .models import Role, UserProfile, FinancialRecord


class RoleSerializer(serializers.ModelSerializer):
    """Serializer for Role model."""

    class Meta:
        model = Role
        fields = ['id', 'name', 'description', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class UserNestedSerializer(serializers.ModelSerializer):
    """Minimal user fields for nesting (avoids recursive profile graphs)."""

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'is_active']
        read_only_fields = fields


class UserProfileNestedSerializer(serializers.ModelSerializer):
    """Profile embedded under User without nesting user again."""

    role = RoleSerializer(read_only=True)

    class Meta:
        model = UserProfile
        fields = ['id', 'role', 'is_active', 'created_at', 'updated_at']
        read_only_fields = fields


class UserSerializer(serializers.ModelSerializer):
    """Full user read representation with profile."""

    profile = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'is_active',
            'date_joined',
            'profile',
        ]
        read_only_fields = fields

    def get_profile(self, obj):
        try:
            return UserProfileNestedSerializer(obj.profile).data
        except UserProfile.DoesNotExist:
            return None


class UserCreateSerializer(serializers.ModelSerializer):
    """Admin-only: create User + UserProfile with initial password and role."""

    password = serializers.CharField(write_only=True, min_length=8)
    role = serializers.ChoiceField(
        choices=['viewer', 'analyst', 'admin'],
        write_only=True,
    )

    class Meta:
        model = User
        fields = [
            'username',
            'password',
            'email',
            'first_name',
            'last_name',
            'role',
        ]

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError('This username is already taken.')
        return value

    def validate_role(self, value):
        if not Role.objects.filter(name=value).exists():
            raise serializers.ValidationError('Invalid role.')
        return value

    def create(self, validated_data):
        role_name = validated_data.pop('role')
        password = validated_data.pop('password')
        role = Role.objects.get(name=role_name)
        user = User.objects.create_user(password=password, **validated_data)
        UserProfile.objects.create(user=user, role=role)
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """Admin-only: update core User fields; keeps profile.is_active in sync with User.is_active."""

    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'is_active']

    def update(self, instance, validated_data):
        user = super().update(instance, validated_data)
        if hasattr(user, 'profile'):
            prof = user.profile
            if prof.is_active != user.is_active:
                prof.is_active = user.is_active
                prof.save(update_fields=['is_active', 'updated_at'])
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """Read serializer for profile detail and list."""

    role = RoleSerializer(read_only=True)
    user = UserNestedSerializer(read_only=True)

    class Meta:
        model = UserProfile
        fields = [
            'id',
            'user',
            'role',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = fields


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    """Admin-only: assign role and profile active flag; syncs Django User.is_active."""

    role = serializers.PrimaryKeyRelatedField(
        queryset=Role.objects.all(),
        required=False,
    )

    class Meta:
        model = UserProfile
        fields = ['is_active', 'role']

    def update(self, instance, validated_data):
        profile = super().update(instance, validated_data)
        User.objects.filter(pk=profile.user_id).update(is_active=profile.is_active)
        profile.user.refresh_from_db(fields=['is_active'])
        return profile


class FinancialRecordSerializer(serializers.ModelSerializer):
    """Serializer for FinancialRecord model with nested user representation."""

    created_by = UserSerializer(read_only=True)
    role = serializers.SerializerMethodField()

    class Meta:
        model = FinancialRecord
        fields = [
            'id',
            'created_by',
            'role',
            'amount',
            'type',
            'category',
            'date',
            'description',
            'created_at',
            'updated_at',
            'is_deleted',
        ]
        read_only_fields = [
            'id',
            'created_by',
            'role',
            'created_at',
            'updated_at',
        ]

    def get_role(self, obj):
        try:
            return obj.created_by.profile.role.name
        except (UserProfile.DoesNotExist, AttributeError):
            return None

    def validate_amount(self, value):
        if value < 0:
            raise serializers.ValidationError('Amount must be non-negative.')
        return value

    def validate_category(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError('Category cannot be empty.')
        return value
