from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.utils import timezone
from datetime import timedelta, date

from cafe.models import Cafe, Table, TableStatus, CafeGame
from users.models import User
from games.models import Game
from billings.models import Invoice
from reservations.models import ReservationStatus, SessionGame, SessionCustomer, Session


class InvoiceCreateAPITestCase(TestCase):
    def setUp(self):
        self.cafe = Cafe.objects.create(name="Test Cafe", address="123 Test St", hourly_rate=20000)

        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpass123",
            cafe=self.cafe,
            role=User.Role.CAFE_OWNER
        )

        self.available_status = TableStatus.objects.create(name='در دسترس')
        self.in_use_status = TableStatus.objects.create(name='در حال استفاده')

        self.reservation_reserved = ReservationStatus.objects.create(name="رزرو شده")
        self.reservation_completed = ReservationStatus.objects.create(name="تکمیل شده")

        self.table = Table.objects.create(
            cafe=self.cafe,
            table_number=1,
            capacity=4,
            status=self.available_status
        )

        self.game = Game.objects.create(
            name="Game 1",
            year_published="2020",
            min_players=2,
            max_players=4,
            play_time_minutes=30,
            min_age=10
        )

        self.cafe_game = CafeGame.objects.create(cafe=self.cafe, game=self.game, count=2, in_use=0)

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        # ساخت session از طریق API
        self.start_time = timezone.now() + timedelta(minutes=30)
        session_data = {
            "table_id": self.table.table_id,
            "start_date": date.today().isoformat(),
            "start_time": self.start_time.strftime("%H:%M"),
            "customer_count": 3,
            "games": [self.game.game_id]
        }
        session_response = self.client.post(reverse("sessions-list"), session_data, format="json")
        self.assertEqual(session_response.status_code, status.HTTP_201_CREATED)

        self.session_id = session_response.data["session_id"]
        self.url = reverse("invoice-list")

    def test_create_invoice_success(self):
        data = {
            "session_id": self.session_id,
            "discount_percent": 10
        }
        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["session_id"], self.session_id)
        self.assertEqual(response.data["discount_percent"], 10.0)
        self.assertIn("details", response.data)
        self.assertTrue(Invoice.objects.filter(session_id=self.session_id).exists())

    def test_create_invoice_invalid_discount(self):
        data = {
            "session_id": self.session_id,
            "discount_percent": 150
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("discount_percent", response.data)

    def test_create_invoice_invalid_session_id(self):
        data = {
            "session_id": 9999,
            "discount_percent": 5
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("session_id", response.data)

    def test_create_invoice_unauthenticated(self):
        self.client.force_authenticate(user=None)
        data = {
            "session_id": self.session_id,
            "discount_percent": 5
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
