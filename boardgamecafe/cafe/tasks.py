from celery import shared_task
from datetime import timedelta
from django.utils import timezone
from s3transfer import logger

from reservations.models import Reservation
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

@shared_task
def send_upcoming_reservation_alerts():
    now = timezone.localtime(timezone.now())
    alert_time = now + timedelta(minutes=30)

    upcoming_reservations = Reservation.objects.filter(
        start_time__range=(now, alert_time),
        status__name='رزرو شده',
        alert_sent=False
    )

    channel_layer = get_channel_layer()

    for reservation in upcoming_reservations:
        logger.info(
            f"ALARM: Reservation {reservation.reservation_id} for table {reservation.table_id} starts at {reservation.start_time}"
        )
        message = {
            "type": "reservation.alert",
            "table_id": reservation.table_id,
            "reservation_id": reservation.reservation_id,
            "customer_name": reservation.customer_name,
            "start_time": reservation.start_time.isoformat(),
            "message": f"Reservation for Table {reservation.table_id} starts in 30 minutes.",
        }
        async_to_sync(channel_layer.group_send)(
            f"table_{reservation.table_id}",
            {
                "type": "send_alert",
                "message": message
            }
        )

        # Mark as alerted
        reservation.alert_sent = True
        reservation.save()
