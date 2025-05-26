from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .models import Invoice, Session
from .serializers import InvoiceCreateSerializer
from cafe.permissions import IsCafeOwnerOrEmployee
from .swagger_schemas import invoice_create_schema


class InvoiceViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        request_body=invoice_create_schema,
        responses={
            201: openapi.Response(
                description="فاکتور با موفقیت ایجاد شد",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "invoice_id": openapi.Schema(type=openapi.TYPE_INTEGER, description="شناسه فاکتور"),
                        "session_id": openapi.Schema(type=openapi.TYPE_INTEGER, description="شناسه سشن"),
                        "total_amount": openapi.Schema(type=openapi.TYPE_NUMBER, description="مبلغ کل"),
                        "discount_percent": openapi.Schema(type=openapi.TYPE_NUMBER, description="درصد تخفیف"),
                        "hourly_rate": openapi.Schema(type=openapi.TYPE_NUMBER, description="نرخ ساعتی"),
                        "details": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            properties={
                                "items": openapi.Schema(
                                    type=openapi.TYPE_ARRAY,
                                    items=openapi.Schema(
                                        type=openapi.TYPE_OBJECT,
                                        properties={
                                            "customer_name": openapi.Schema(type=openapi.TYPE_STRING, description="نام مشتری"),
                                            "join_time": openapi.Schema(type=openapi.TYPE_STRING, format="date-time", description="زمان ورود"),
                                            "leave_time": openapi.Schema(type=openapi.TYPE_STRING, format="date-time", description="زمان خروج", nullable=True),
                                            "duration_hours": openapi.Schema(type=openapi.TYPE_NUMBER, description="مدت زمان (ساعت)"),
                                            "amount": openapi.Schema(type=openapi.TYPE_NUMBER, description="مبلغ")
                                        }
                                    )
                                ),
                                "total_amount": openapi.Schema(type=openapi.TYPE_NUMBER, description="مبلغ کل"),
                                "discount_percent": openapi.Schema(type=openapi.TYPE_NUMBER, description="درصد تخفیف"),
                                "hourly_rate": openapi.Schema(type=openapi.TYPE_NUMBER, description="نرخ ساعتی")
                            }
                        )
                    }
                )
            ),
            400: "داده‌های ارسال‌شده نامعتبر هستند.",
            401: "احراز هویت نامعتبر است.",
            404: "سشن یافت نشد."
        }
    )
    def create(self, request):
        """ایجاد یک فاکتور جدید برای سشن مشخص‌شده"""
        session_id = request.data['session_id']
        session = Session.objects.get(session_id=session_id)
        serializer = InvoiceCreateSerializer(data=request.data)
        if serializer.is_valid():
            Invoice.objects.filter(session=session).delete()
            invoice = Invoice(
                session=session,
                discount_percent=serializer.validated_data.get('discount_percent', 0)
            )
            invoice.save()
            details = invoice.get_invoice_details()
            return Response({
                'invoice_id': invoice.invoice_id,
                'session_id': invoice.session.session_id,
                'total_amount': float(invoice.total_amount),
                'discounted_total_amount': float(invoice.total_amount_discounted),
                'discount_percent': float(invoice.discount_percent),
                'hourly_rate': float(invoice.hourly_rate),
                'details': details
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        responses={
            200: openapi.Response(
                description="فاکتور با موفقیت بازیابی شد",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "invoice_id": openapi.Schema(type=openapi.TYPE_INTEGER, description="شناسه فاکتور"),
                        "session_id": openapi.Schema(type=openapi.TYPE_INTEGER, description="شناسه سشن"),
                        "total_amount": openapi.Schema(type=openapi.TYPE_NUMBER, description="مبلغ کل"),
                        "discount_percent": openapi.Schema(type=openapi.TYPE_NUMBER, description="درصد تخفیف"),
                        "hourly_rate": openapi.Schema(type=openapi.TYPE_NUMBER, description="نرخ ساعتی"),
                        "details": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            properties={
                                "items": openapi.Schema(
                                    type=openapi.TYPE_ARRAY,
                                    items=openapi.Schema(
                                        type=openapi.TYPE_OBJECT,
                                        properties={
                                            "customer_name": openapi.Schema(type=openapi.TYPE_STRING, description="نام مشتری"),
                                            "join_time": openapi.Schema(type=openapi.TYPE_STRING, format="date-time", description="زمان ورود"),
                                            "leave_time": openapi.Schema(type=openapi.TYPE_STRING, format="date-time", description="زمان خروج", nullable=True),
                                            "duration_hours": openapi.Schema(type=openapi.TYPE_NUMBER, description="مدت زمان (ساعت)"),
                                            "amount": openapi.Schema(type=openapi.TYPE_NUMBER, description="مبلغ")
                                        }
                                    )
                                ),
                                "total_amount": openapi.Schema(type=openapi.TYPE_NUMBER, description="مبلغ کل"),
                                "discount_percent": openapi.Schema(type=openapi.TYPE_NUMBER, description="درصد تخفیف"),
                                "hourly_rate": openapi.Schema(type=openapi.TYPE_NUMBER, description="نرخ ساعتی")
                            }
                        )
                    }
                )
            ),
            401: "احراز هویت نامعتبر است.",
            404: "سشن یا فاکتور یافت نشد."
        }
    )
    def retrieve(self, request, pk=None):
        """بازیابی فاکتور برای سشن مشخص‌شده"""
        session = get_object_or_404(Session, session_id=pk)
        invoice = get_object_or_404(Invoice, session=session)
        details = invoice.get_invoice_details()
        return Response({
            'invoice_id': invoice.invoice_id,
            'session_id': invoice.session.session_id,
            'total_amount': float(invoice.total_amount),
            'discount_percent': float(invoice.discount_percent),
            'hourly_rate': float(invoice.hourly_rate),
            'details': details
        }, status=status.HTTP_200_OK)
