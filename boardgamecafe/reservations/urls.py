# reservations/urls.py
from django.urls import path
from .views import CreateSessionView, EndSessionView, EndCustomerSessionView

urlpatterns = [
    path('create-session/', CreateSessionView.as_view(), name='create-session'),
    path('end-session/', EndSessionView.as_view(), name='end-session'),
    path('end-customer-session/', EndCustomerSessionView.as_view(), name='end-customer-session'),
]
