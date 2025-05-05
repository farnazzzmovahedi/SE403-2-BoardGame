# cafe/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from cafe.views import CafeGameViewSet, TableViewSet, CafeViewSet
from users.views import UserProfileView

router = DefaultRouter()
router.register(r'cafes/(?P<cafe_id>\d+)/games', CafeGameViewSet, basename='cafe-games')
router.register(r'cafes/(?P<cafe_id>\d+)/tables', TableViewSet, basename='cafe-tables')
router.register(r'cafes', CafeViewSet, basename='cafe')  # اصلاح مسیر برای CafeViewSet

urlpatterns = [
    path('me/', UserProfileView.as_view(), name='user-profile'),
    path('', include(router.urls)),
]