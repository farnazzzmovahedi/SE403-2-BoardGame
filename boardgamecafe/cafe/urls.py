from django.urls import path, include
from rest_framework.routers import DefaultRouter
from cafe.views import CafeGameViewSet, TableViewSet, CafeViewSet
from users.views import UserProfileView

router = DefaultRouter()
router.register(r'games', CafeGameViewSet, basename='cafe-games')
router.register(r'tables', TableViewSet, basename='cafe-tables')
router.register(r'', CafeViewSet, basename='cafe')

urlpatterns = [
    path('me/', UserProfileView.as_view(), name='user-profile'),
    path('', include(router.urls)),
]