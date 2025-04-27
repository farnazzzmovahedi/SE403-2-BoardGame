from django.urls import path
from .views import CreateSessionView

urlpatterns = [
    path('create-session/', CreateSessionView.as_view(), name='create-session'),
]
