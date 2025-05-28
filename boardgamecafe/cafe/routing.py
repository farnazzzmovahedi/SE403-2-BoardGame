from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/reservations/(?P<table_id>\d+)/$', consumers.ReservationConsumer.as_asgi()),
]