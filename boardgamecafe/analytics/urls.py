# analytics/urls.py
from django.urls import path

from analytics.views import GameUsageCountView

urlpatterns = [
    path('analytics/', GameUsageCountView.as_view(), name='game-usage-list'),
]