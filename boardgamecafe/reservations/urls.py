# reservations/urls.py
from .views import CreateSessionView, EndSessionView, EndCustomerSessionView
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ReservationViewSet

urlpatterns = [
    path('create-session/', CreateSessionView.as_view(), name='create-session'),
    path('end-session/', EndSessionView.as_view(), name='end-session'),
    path('end-customer-session/', EndCustomerSessionView.as_view(), name='end-customer-session'),
]



# Create a router and register our viewset with it
router = DefaultRouter()
router.register(r'reservations', ReservationViewSet, basename='reservations')

# The API URLs are now determined automatically by the router
urlpatterns = [
    path('', include(router.urls)),
]