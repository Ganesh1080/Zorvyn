"""
URL configuration for finance_dashboard project.
"""

from django.contrib import admin
from django.urls import path, include
from rest_framework import routers
from core import views

# Create a router and register our viewsets with it.
router = routers.DefaultRouter()
router.register(r'roles', views.RoleViewSet)
router.register(r'users', views.UserViewSet)
router.register(r'profiles', views.UserProfileViewSet)
router.register(r'records', views.FinancialRecordViewSet)
router.register(r'dashboard', views.DashboardSummaryViewSet, basename='dashboard')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),
]