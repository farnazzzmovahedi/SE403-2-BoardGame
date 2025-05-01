# reservations/urls.py
from django.urls import path
from rest_framework.routers import DefaultRouter
from reservations.views import SessionViewSet


router = DefaultRouter()
router.register(r'api/sessions', SessionViewSet, basename='sessions')

urlpatterns = []
