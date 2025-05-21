from django.contrib import admin
from django.urls import path, include, re_path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

schema_view = get_schema_view(
   openapi.Info(
      title="Boardino API",
      default_version='v1',
      description="""
This API provides access to the Boardino backend system, including:

- User registration and authentication
- Cafe games and tables management
- Board games catalog and availability
- Cafe reservations management

All endpoints are RESTful and require proper authorization via JWT tokens.
""",
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # Authentication
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Apps
    path('api/', include('cafe.urls')),  # All cafe-related endpoints including games etc.
    path('api/', include('games.urls')),  # Create a games/urls.py for GameListView and other games endpoints
    path('api/', include('users.urls')),  # If you have user profile or registration views
    path('api/', include('reservations.urls')),
    path('api/', include('billings.urls')),
    path('api/', include('analytics.urls')),

    # Swagger and Redoc
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]
