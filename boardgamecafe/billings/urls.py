from django.urls import path
from .views import InvoiceCreateView

urlpatterns = [
    path('invoices/create/', InvoiceCreateView.as_view(), name='invoice-create'),
]