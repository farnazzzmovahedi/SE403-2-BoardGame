# urls.py
from django.urls import path
from .views import CreateSessionView, EndSessionView

urlpatterns = [
    path('create-session/', CreateSessionView.as_view(), name='create-session'),
    path('end-session/', EndSessionView.as_view(), name='end-session'),
]