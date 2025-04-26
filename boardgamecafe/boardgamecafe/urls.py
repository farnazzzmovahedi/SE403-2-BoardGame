# boardgamecafe/urls.py
from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from cafe.views import ShowCafeGamesView
from games.views import GameListView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('cafe.urls')),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('games/', GameListView.as_view(), name='game-list'),
    path('cafes/<int:cafe_id>/games/', ShowCafeGamesView.as_view(), name='show-cafe-games'),
    path('api/cafe/', include('cafe.urls')),
]