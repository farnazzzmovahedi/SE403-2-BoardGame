from django.urls import re_path
from cafe.consumers import ReservationConsumer

websocket_urlpatterns = [
    re_path(r'ws/notifications/$', ReservationConsumer.as_asgi()),
]