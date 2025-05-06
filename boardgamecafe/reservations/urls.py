# reservations/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ReservationViewSet, SessionViewSet, CustomerSessionViewSet

router = DefaultRouter()
router.register(r'sessions', SessionViewSet, basename='sessions')
router.register(r'reservations', ReservationViewSet, basename='reservations')
router.register(r'customer-sessions', CustomerSessionViewSet, basename='customer-session')

# The API URLs are now determined automatically by the router
urlpatterns = [
    path('', include(router.urls)),
]