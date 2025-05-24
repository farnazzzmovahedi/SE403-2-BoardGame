from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import action
from django.shortcuts import get_object_or_404
from .models import Invoice, Session
from .serializers import InvoiceCreateSerializer
from cafe.permissions import IsCafeOwnerOrEmployee


class InvoiceViewSet(viewsets.GenericViewSet):
    permission_classes = [IsAuthenticated, IsCafeOwnerOrEmployee]
    queryset = Invoice.objects.all()

    def get_serializer_class(self):
        if self.action == 'create_session_invoice':
            return InvoiceCreateSerializer
        return None  # برای GET نیازی به سریالایزر نداریم

    @action(detail=False, methods=['post'], url_path='session/(?P<session_id>\d+)')
    def create_session_invoice(self, request, session_id=None):
        # بررسی وجود سشن
        session = get_object_or_404(Session, session_id=session_id)

        # اعتبارسنجی داده‌های ورودی با سریالایزر
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            # حذف فاکتور موجود برای این سشن (اگر وجود داشته باشد)
            Invoice.objects.filter(session=session).delete()

            # ایجاد فاکتور جدید
            invoice = Invoice(
                session=session,
                discount_percent=serializer.validated_data.get('discount_percent', 0)
            )
            invoice.save()

            # دریافت جزئیات فاکتور
            details = invoice.get_invoice_details()
            return Response({
                'invoice_id': invoice.invoice_id,
                'session_id': invoice.session.session_id,
                'total_amount': float(invoice.total_amount),
                'discount_percent': float(invoice.discount_percent),
                'hourly_rate': float(invoice.hourly_rate),
                'details': details
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'], url_path='session/(?P<session_id>\d+)')
    def get_session_invoice(self, request, session_id=None):
        # بررسی وجود سشن
        session = get_object_or_404(Session, session_id=session_id)

        # بازیابی فاکتور برای سشن
        invoice = get_object_or_404(self.queryset, session=session)

        # دریافت جزئیات فاکتور
        details = invoice.get_invoice_details()
        return Response({
            'invoice_id': invoice.invoice_id,
            'session_id': invoice.session.session_id,
            'total_amount': float(invoice.total_amount),
            'discount_percent': float(invoice.discount_percent),
            'hourly_rate': float(invoice.hourly_rate),
            'details': details
        }, status=status.HTTP_200_OK)
