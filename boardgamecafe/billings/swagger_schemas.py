# billings/swagger_schemas.py
from drf_yasg import openapi

invoice_create_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        "session_id": openapi.Schema(type=openapi.TYPE_INTEGER, description="شناسه نشست"),
        "discount_percent": openapi.Schema(type=openapi.TYPE_NUMBER, description="درصد تخفیف (0 تا 100)", nullable=True)
    }
)

invoice_response_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        "invoice_id": openapi.Schema(type=openapi.TYPE_INTEGER, description="شناسه فاکتور"),
        "session_id": openapi.Schema(type=openapi.TYPE_INTEGER, description="شناسه سشن"),
        "total_amount": openapi.Schema(type=openapi.TYPE_NUMBER, description="مبلغ کل"),
        "discounted_total_amount": openapi.Schema(type=openapi.TYPE_NUMBER, description="مبلغ کل پس از تخفیف"),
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