# analytics/urls.py
from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import GameUsageViewSet, InvoiceReportViewSet

router = DefaultRouter()
router.register(r'analytics', GameUsageViewSet, basename='game-usage')
router.register(r'analytics/invoice', InvoiceReportViewSet, basename='invoice-reports')

urlpatterns = router.urls
