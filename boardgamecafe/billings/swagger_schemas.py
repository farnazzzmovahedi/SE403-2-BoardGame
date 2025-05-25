from drf_yasg import openapi

invoice_create_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        "session_id": openapi.Schema(type=openapi.TYPE_INTEGER, description="شناسه سشن"),
        "discount_percent": openapi.Schema(type=openapi.TYPE_NUMBER, description="درصد تخفیف (0 تا 100)", nullable=True)
    }
)