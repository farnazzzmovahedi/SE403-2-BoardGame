from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import action
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse
from .models import Invoice, Session
from .serializers import InvoiceCreateSerializer
from cafe.permissions import IsCafeOwnerOrEmployee

class InvoiceViewSet(viewsets.GenericViewSet):
    permission_classes = [IsAuthenticated, IsCafeOwnerOrEmployee]
    queryset = Invoice.objects.all()

    def get_serializer_class(self):
        if self.action == 'create_session_invoice':
            return InvoiceCreateSerializer
        return None

    @extend_schema(
        summary="ایجاد فاکتور جدید برای یک سشن",
        description="فاکتور قبلی برای سشن مشخص‌شده (در صورت وجود) حذف می‌شود و یک فاکتور جدید ایجاد می‌شود.",
        parameters=[
            OpenApiParameter(
                name='session_id',
                type=int,
                location=OpenApiParameter.PATH,
                description="شناسه سشن برای ایجاد فاکتور"
            )
        ],
        request=InvoiceCreateSerializer,
        responses={
            201: OpenApiResponse(
                description="فاکتور با موفقیت ایجاد شد",
                response={
                    'type': 'object',
                    'properties': {
                        'invoice_id': {'type': 'integer'},
                        'session_id': {'type': 'integer'},
                        'total_amount': {'type': 'number'},
                        'discount_percent': {'type': 'number'},
                        'hourly_rate': {'type': 'number'},
                        'details': {
                            'type': 'object',
                            'properties': {
                                'items': {
                                    'type': 'array',
                                    'items': {
                                        'type': 'object',
                                        'properties': {
                                            'customer_name': {'type': 'string'},
                                            'join_time': {'type': 'string', 'format': 'date-time'},
                                            'leave_time': {'type': 'string', 'format': 'date-time'},
                                            'duration_hours': {'type': 'number'},
                                            'amount': {'type': 'number'}
                                        }
                                    }
                                },
                                'total_amount': {'type': 'number'},
                                'discount_percent': {'type': 'number'},
                                'hourly_rate': {'type': 'number'}
                            }
                        }
                    }
                }
            ),
            400: OpenApiResponse(description="داده‌های ورودی نامعتبر"),
            404: OpenApiResponse(description="سشن یافت نشد")
        }
    )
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

    @extend_schema(
        summary="بازیابی فاکتور یک سشن",
        description="فاکتور مربوط به سشن مشخص‌شده را بازیابی می‌کند.",
        parameters=[
            OpenApiParameter(
                name='session_id',
                type=int,
                location=OpenApiParameter.PATH,
                description="شناسه سشن برای بازیابی فاکتور"
            )
        ],
        responses={
            200: OpenApiResponse(
                description="فاکتور با موفقیت بازیابی شد",
                response={
                    'type': 'object',
                    'properties': {
                        'invoice_id': {'type': 'integer'},
                        'session_id': {'type': 'integer'},
                        'total_amount': {'type': 'number'},
                        'discount_percent': {'type': 'number'},
                        'hourly_rate': {'type': 'number'},
                        'details': {
                            'type': 'object',
                            'properties': {
                                'items': {
                                    'type': 'array',
                                    'items': {
                                        'type': 'object',
                                        'properties': {
                                            'customer_name': {'type': 'string'},
                                            'join_time': {'type': 'string', 'format': 'date-time'},
                                            'leave_time': {'type': 'string', 'format': 'date-time'},
                                            'duration_hours': {'type': 'number'},
                                            'amount': {'type': 'number'}
                                        }
                                    }
                                },
                                'total_amount': {'type': 'number'},
                                'discount_percent': {'type': 'number'},
                                'hourly_rate': {'type': 'number'}
                            }
                        }
                    }
                }
            ),
            404: OpenApiResponse(description="سشن یا فاکتور یافت نشد")
        }
    )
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