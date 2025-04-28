from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # Authentication
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Apps
    path('api/', include('cafe.urls')),  # All cafe-related endpoints including games etc.
    path('api/games/', include('games.urls')),  # Create a games/urls.py for GameListView and other games endpoints
    path('api/', include('users.urls')),  # If you have user profile or registration views
    path('api/', include('reservations.urls')),
]
