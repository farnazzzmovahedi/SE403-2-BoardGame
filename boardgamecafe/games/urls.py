from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import GameViewSet

router = DefaultRouter()
router.register(r'games-catalog', GameViewSet, basename='games-catalog')

urlpatterns = [
    path('', include(router.urls)),
]
