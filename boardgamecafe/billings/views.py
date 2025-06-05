# billings/views.py
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from django.shortcuts import get_object_or_404

from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Invoice, Session
from .serializers import InvoiceCreateSerializer
from .swagger_schemas import invoice_create_schema, invoice_response_schema


class InvoiceViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        request_body=invoice_create_schema,
        responses={
            201: openapi.Response(description="فاکتور با موفقیت ایجاد شد", schema=invoice_response_schema),
            400: "داده‌های ارسال‌شده نامعتبر هستند.",
            401: "احراز هویت نامعتبر است.",
            404: "سشن یافت نشد."
        }
    )
    def create(self, request):
        """ایجاد یک فاکتور جدید برای نشست مشخص‌شده"""
        serializer = InvoiceCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        session_id = serializer.validated_data['session_id']
        session = get_object_or_404(Session, session_id=session_id)

        Invoice.objects.filter(session=session).delete()

        invoice = Invoice(
            session=session,
            discount_percent=serializer.validated_data.get('discount_percent', 0)
        )
        invoice.save()

        details = invoice.get_invoice_details()

        return Response({
            'invoice_id': invoice.invoice_id,
            'session_id': session.session_id,
            'total_amount': float(invoice.total_amount),
            'discounted_total_amount': float(invoice.total_amount_discounted),
            'discount_percent': float(invoice.discount_percent),
            'hourly_rate': float(invoice.hourly_rate),
            'details': details,
        }, status=status.HTTP_201_CREATED)