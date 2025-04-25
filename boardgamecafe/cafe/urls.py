# cafe/urls.py
from django.urls import path
from games.views import GameListView
from users.views import UserProfileView
from . import views
from .views import CafeGamesView


urlpatterns = [
    path('me/', UserProfileView.as_view(), name='user-profile'),
    path('games/', GameListView.as_view(), name='game-list'),
    path('cafes/<int:cafe_id>/games/', CafeGamesView.as_view(), name='cafe-games'),
]
