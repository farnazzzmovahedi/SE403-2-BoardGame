from django.urls import path, include
from rest_framework.routers import DefaultRouter
from cafe.views import CafeGameViewSet, TableViewSet
from games.views import GameListView
from users.views import UserProfileView

router = DefaultRouter()
router.register(r'cafes/(?P<cafe_id>\d+)/games', CafeGameViewSet, basename='cafe-games')
router.register(r'cafes/(?P<cafe_id>\d+)/tables', TableViewSet, basename='cafe-tables')

urlpatterns = [
    path('me/', UserProfileView.as_view(), name='user-profile'),
    path('games/', GameListView.as_view(), name='game-list'),
    path('', include(router.urls)),
]
