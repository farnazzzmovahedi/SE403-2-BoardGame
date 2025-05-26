# analytics/views.py
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Count
from .models import GameUsage
from cafe.models import CafeGame
from django.utils.dateparse import parse_datetime
from django.db.models import Sum
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from billings.models import Invoice
from jalali_date import datetime2jalali, date2jalali
from datetime import timedelta, datetime


class GameUsageCountView(APIView):
    def get(self, request):
        # Check if user is associated with a cafe
        user = request.user
        cafe = getattr(user, 'cafe', None)
        if not cafe:
            return Response({"error": "User is not associated with any cafe"}, status=status.HTTP_403_FORBIDDEN)

        # Count usage per game for the user's cafe
        usage_counts = GameUsage.objects.filter(cafe=cafe).values('game').annotate(
            usage_count=Count('game')
        ).order_by('-usage_count')

        # Build response with CafeGame details
        result = []
        for usage in usage_counts:
            game_id = usage['game']
            usage_count = usage['usage_count']
            try:
                # Find matching CafeGame
                cafe_game = CafeGame.objects.get(cafe=cafe, game__id=game_id)
                result.append({
                    'cafe_game_id': cafe_game.cafe_game_id,
                    'game_name': cafe_game.game.name,
                    'cafe_name': cafe.name,
                    'usage_count': usage_count
                })
            except CafeGame.DoesNotExist:
                # Skip if no matching CafeGame is found
                continue

        return Response(result, status=status.HTTP_200_OK)


class InvoiceReportAPIView(APIView):
    @swagger_auto_schema(
        operation_description="بر اساس بازه‌ی زمانی و نوع دوره (هفتگی/ماهانه/سالانه)، مجموع مبالغ فاکتورها را محاسبه می‌کند.",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['start_date', 'end_date', 'period_type'],
            properties={
                'start_date': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format='date-time',
                    example='2024-01-01T00:00:00Z',
                    description='تاریخ شروع (میلادی، فرمت ISO)'
                ),
                'end_date': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format='date-time',
                    example='2024-12-31T23:59:59Z',
                    description='تاریخ پایان (میلادی، فرمت ISO)'
                ),
                'period_type': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    enum=['weekly', 'monthly', 'yearly'],
                    description='نوع گزارش: هفتگی، ماهانه یا سالانه'
                ),
            },
        ),
        responses={
            200: openapi.Response(
                description="لیست گزارش‌ها",
                examples={
                    "application/json": [
                        {
                            "label": "1403 / 01",
                            "total_amount": 2500000.0,
                            "total_amount_discounted": 2000000.0
                        },
                        {
                            "label": "1403 / 02",
                            "total_amount": 1800000.0,
                            "total_amount_discounted": 1700000.0
                        }
                    ]
                }
            ),
            400: openapi.Response(description="خطای ورودی نامعتبر")
        }
    )
    def post(self, request):
        start_date_str = request.data.get("start_date")
        end_date_str = request.data.get("end_date")
        period = request.data.get("period_type")

        if not (start_date_str and end_date_str and period):
            return Response({"error": "مقادیر ارسالی ناقص هستند."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            start_date = parse_datetime(start_date_str)
            end_date = parse_datetime(end_date_str)
            assert period in ["weekly", "monthly", "yearly"]
        except:
            return Response({"error": "ورودی نامعتبر است."}, status=status.HTTP_400_BAD_REQUEST)

        result = []
        current = start_date

        while current <= end_date:
            if period == "weekly":
                period_end = current + timedelta(days=6)
                label = f"هفته {date2jalali(current).strftime('%Y/%m/%d')} - {date2jalali(period_end).strftime('%Y/%m/%d')}"

            elif period == "monthly":
                jdate = date2jalali(current)
                j_start = datetime(jdate.year, jdate.month, 1)
                if jdate.month == 12:
                    j_end = datetime(jdate.year + 1, 1, 1) - timedelta(days=1)
                else:
                    j_end = datetime(jdate.year, jdate.month + 1, 1) - timedelta(days=1)
                period_end = j_end
                label = f"{jdate.year} / {str(jdate.month).zfill(2)}"

            elif period == "yearly":
                jdate = date2jalali(current)
                j_start = datetime(jdate.year, 1, 1)
                j_end = datetime(jdate.year + 1, 1, 1) - timedelta(days=1)
                period_end = j_end
                label = f"سال {jdate.year}"

            invoices = Invoice.objects.filter(
                session__start_time__gte=current,
                session__start_time__lte=period_end
            ).aggregate(
                total=Sum('total_amount'),
                total_discounted=Sum('total_amount_discounted')
            )

            result.append({
                "label": label,
                "total_amount": float(invoices['total'] or 0),
                "total_amount_discounted": float(invoices['total_discounted'] or 0),
            })

            # رفتن به بازه‌ی بعدی
            if period == "weekly":
                current += timedelta(days=7)
            else:
                current = period_end + timedelta(days=1)

        return Response(result, status=status.HTTP_200_OK)
