# analytics/views.py
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from django.conf import settings
from django.db.models import Count, Sum
from django.utils.dateparse import parse_datetime
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema

from jalali_date import date2jalali

from .models import GameUsage
from cafe.models import CafeGame
from billings.models import Invoice
from .serializers import GameUsageCountSerializer


class GameUsageCountView(APIView):
    def get(self, request):
        user = request.user
        cafe = getattr(user, 'cafe', None)
        if not cafe:
            return Response({"error": "کاربر به هیچ کافه‌ای مرتبط نیست"}, status=status.HTTP_403_FORBIDDEN)

        usage_counts = GameUsage.objects.filter(cafe=cafe).values('game').annotate(
            usage_count=Count('game')
        ).order_by('-usage_count')

        result = []
        for usage in usage_counts:
            game_id = usage['game']
            usage_count = usage['usage_count']
            try:
                cafe_game = CafeGame.objects.get(cafe=cafe, game__game_id=game_id)
                result.append({
                    'cafe_game_id': cafe_game.cafe_game_id,
                    'game_name': cafe_game.game.name,
                    'cafe_name': cafe.name,
                    'usage_count': usage_count,
                    'image_url': cafe_game.game.image_url  # اضافه کردن image_url
                })
            except CafeGame.DoesNotExist:
                continue

        serializer = GameUsageCountSerializer(result, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


def jalali_year_start_end_gregorian(year: int):
    tz = ZoneInfo(settings.TIME_ZONE)
    start = datetime(year + 621, 3, 21, 0, 0, tzinfo=tz)
    try:
        end = datetime(year + 622, 3, 20, 23, 59, 59, tzinfo=tz)
        if date2jalali(end).day not in [29, 30]:
            end -= timedelta(days=1)
    except ValueError:
        end = datetime(year + 622, 3, 19, 23, 59, 59, tzinfo=tz)
    return start, end


class InvoiceReportAPIView(APIView):
    @swagger_auto_schema(
        operation_description="محاسبه مجموع مبالغ فاکتورها بر اساس بازه‌ی زمانی و نوع گزارش.",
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
                description="لیست گزارش‌ها و مجموع کل",
                examples={
                    "application/json": {
                        "reports": [
                            {
                                "label": "1403/01/04 - 1403/01/10",
                                "total_amount": 2500000.0,
                                "total_amount_discounted": 2000000.0
                            }
                        ],
                        "grand_total": {
                            "total_amount": 10000000.0,
                            "total_amount_discounted": 8000000.0
                        }
                    }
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

            if timezone.is_naive(start_date):
                start_date = timezone.make_aware(start_date, timezone.get_default_timezone())
            if timezone.is_naive(end_date):
                end_date = timezone.make_aware(end_date, timezone.get_default_timezone())

            assert period in ["weekly", "monthly", "yearly"]
        except Exception:
            return Response({"error": "ورودی نامعتبر است."}, status=status.HTTP_400_BAD_REQUEST)

        # محاسبه مجموع کل برای بازه
        grand_total = Invoice.objects.filter(
            session__start_time__gte=start_date,
            session__start_time__lte=end_date
        ).aggregate(
            total=Sum('total_amount'),
            total_discounted=Sum('total_amount_discounted')
        )

        result = []

        if period == "weekly":
            weekday = date2jalali(start_date).weekday()  # شنبه = 0
            label_start = start_date - timedelta(days=weekday)

            while label_start <= end_date:
                label_end = label_start + timedelta(days=6)
                actual_start = max(start_date, label_start)
                actual_end = min(end_date, label_end)

                invoices = Invoice.objects.filter(
                    session__start_time__gte=actual_start,
                    session__start_time__lte=actual_end
                ).aggregate(
                    total=Sum('total_amount'),
                    total_discounted=Sum('total_amount_discounted')
                )

                label = f"{date2jalali(label_start).strftime('%Y/%m/%d')} - {date2jalali(label_end).strftime('%Y/%m/%d')}"
                result.append({
                    "label": label,
                    "total_amount": float(invoices['total'] or 0),
                    "total_amount_discounted": float(invoices['total_discounted'] or 0),
                })

                label_start += timedelta(days=7)

        elif period == "monthly":
            current = timezone.localtime(start_date)

            while current <= timezone.localtime(end_date):
                j_start = date2jalali(current)

                # اول ماه شمسی
                start = current
                while date2jalali(start).day != 1:
                    start -= timedelta(days=1)

                # آخر ماه شمسی
                end = current
                if j_start.month == 12:
                    while date2jalali(end).year != j_start.year + 1:
                        end += timedelta(days=1)
                else:
                    while date2jalali(end).month != j_start.month + 1:
                        end += timedelta(days=1)
                end -= timedelta(days=1)

                actual_start = max(current, start)
                actual_end = min(end_date, end)

                invoices = Invoice.objects.filter(
                    session__start_time__gte=actual_start,
                    session__start_time__lte=actual_end
                ).aggregate(
                    total=Sum('total_amount'),
                    total_discounted=Sum('total_amount_discounted')
                )

                label = f"{j_start.year} / {str(j_start.month).zfill(2)}"
                result.append({
                    "label": label,
                    "total_amount": float(invoices['total'] or 0),
                    "total_amount_discounted": float(invoices['total_discounted'] or 0),
                })

                current = end + timedelta(days=1)

        elif period == "yearly":
            start_year = date2jalali(start_date).year
            end_year = date2jalali(end_date).year

            for year in range(start_year, end_year + 1):
                g_start, g_end = jalali_year_start_end_gregorian(year)
                actual_start = max(start_date, g_start)
                actual_end = min(end_date, g_end)

                if actual_start > actual_end:
                    continue

                invoices = Invoice.objects.filter(
                    session__start_time__gte=actual_start,
                    session__start_time__lte=actual_end
                ).aggregate(
                    total=Sum('total_amount'),
                    total_discounted=Sum('total_amount_discounted')
                )

                result.append({
                    "label": f"سال {year}",
                    "total_amount": float(invoices['total'] or 0),
                    "total_amount_discounted": float(invoices['total_discounted'] or 0),
                })

        # ساختار پاسخ با اضافه کردن مجموع کل
        response_data = {
            "reports": result,
            "grand_total": {
                "total_amount": float(grand_total['total'] or 0),
                "total_amount_discounted": float(grand_total['total_discounted'] or 0)
            }
        }

        return Response(response_data, status=status.HTTP_200_OK)
