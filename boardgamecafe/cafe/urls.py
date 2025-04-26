# cafe/urls.py
from django.urls import path
from games.views import GameListView
from users.views import UserProfileView
from .views import AddGameToCafeView, AddNewGameToCafeView, EditCafeGameView, DeleteCafeGameView, \
    ShowCafeGamesView

urlpatterns = [
    path('me/', UserProfileView.as_view(), name='user-profile'),
    path('games/', GameListView.as_view(), name='game-list'),
    path('cafes/<int:cafe_id>/games/', ShowCafeGamesView.as_view(), name='show-cafe-games'),

    path('add-game-to-cafe/', AddGameToCafeView.as_view(), name='add-game-to-cafe'),
    path('add-new-game-to-cafe/', AddNewGameToCafeView.as_view(), name='add-new-game-to-cafe'),
    path('cafe/edit-game/cafe/<int:cafe_id>/game/<str:game_name>/', EditCafeGameView.as_view(), name='edit-cafe-game'),
    path('cafe/delete-game/cafe/<int:cafe_id>/game/<str:game_name>/', DeleteCafeGameView.as_view(), name='delete-cafe-game'),

]
