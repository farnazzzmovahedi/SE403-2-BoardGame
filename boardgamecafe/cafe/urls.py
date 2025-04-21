# cafe/urls.py
from django.urls import path
from . import views
from .views import GameListView, CafeGamesView


urlpatterns = [
    path('me/', views.UserProfileView.as_view(), name='user-profile'),
    path('games/', GameListView.as_view(), name='game-list'),
    path('cafe-games/', CafeGamesView.as_view(), name='cafe-games'),
]

