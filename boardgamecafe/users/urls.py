from .views import UserProfileView, EmployeeManagementViewSet, PasswordResetRequestView, PasswordResetConfirmView, \
    ChangePasswordView
from django.urls import path, include
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'employees', EmployeeManagementViewSet, basename='employee')

urlpatterns = [
    path('me/', UserProfileView.as_view(), name='user-profile'),
    path('me/change-password/', ChangePasswordView.as_view(), name='change-passwor d'),
    path('', include(router.urls)),
    
    # Password Reset URLs
    path('password-reset/', PasswordResetRequestView.as_view(), name='password-reset-request'),
    path('password-reset/<str:uidb64>/<str:token>/', PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
]
