# analytics/urls.py
from django.urls import path

from analytics.views import GameUsageCountView, InvoiceReportAPIView

urlpatterns = [
    path('analytics/', GameUsageCountView.as_view(), name='game-usage-list'),
    path('analytics/invoice/', InvoiceReportAPIView.as_view()),
]