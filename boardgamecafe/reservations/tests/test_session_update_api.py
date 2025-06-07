from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.utils import timezone
from datetime import timedelta, date

from reservations.models import Session, SessionCustomer, SessionGame, ReservationStatus
from cafe.models import Cafe, Table, TableStatus, CafeGame
from users.models import User
from games.models import Game


class SessionUpdateAPITestCase(TestCase):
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
        self.reserved_status = TableStatus.objects.create(name='رزرو شده')

        self.reserved_status = ReservationStatus.objects.create(name="رزرو شده")
        self.completed_status = ReservationStatus.objects.create(name="تکمیل شده")

        self.table = Table.objects.create(
            cafe=self.cafe,
            table_number=1,
            capacity=4,
            status=self.in_use_status
        )

        self.game1 = Game.objects.create(
            name="Game 1", year_published="2020",
            min_players=2, max_players=4, play_time_minutes=30, min_age=10
        )
        self.game2 = Game.objects.create(
            name="Game 2", year_published="2021",
            min_players=2, max_players=5, play_time_minutes=45, min_age=12
        )

        self.cafe_game1 = CafeGame.objects.create(cafe=self.cafe, game=self.game1, count=2, in_use=1)
        self.cafe_game2 = CafeGame.objects.create(cafe=self.cafe, game=self.game2, count=2, in_use=0)

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.session = Session.objects.create(
            table=self.table,
            start_time=timezone.now() - timedelta(hours=1),
            end_time=None
        )

        SessionGame.objects.create(session=self.session, cafe_game=self.cafe_game1)

        SessionCustomer.objects.create(
            session=self.session,
            name="Test Customer",
            join_time=timezone.now() - timedelta(minutes=30)
        )

        self.url = reverse("sessions-detail", args=[self.session.session_id])

    def test_update_session_success(self):
        data = {
            "games": [self.cafe_game2.cafe_game_id],
        }
        response = self.client.put(self.url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["assigned_games"][0]["game_name"], self.game2.name)

    def test_update_session_invalid_id(self):
        invalid_url = reverse("sessions-detail", args=[9999])
        response = self.client.put(invalid_url, {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_session_unauthenticated(self):
        self.client.force_authenticate(user=None)
        response = self.client.put(self.url, {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_update_session_with_invalid_game(self):
        data = {
            "games": [9999],  # Invalid CafeGame ID
        }
        response = self.client.put(self.url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("games", response.data)

    def test_table_status_remains_in_use_after_update(self):
        self.table.status = self.in_use_status
        self.table.save()

        data = {
            "games": [self.cafe_game1.cafe_game_id],
        }
        response = self.client.put(self.url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.table.refresh_from_db()
        self.assertEqual(self.table.status.name, "در حال استفاده")

    def test_update_session_with_end_time_and_date(self):
        end_time = "20:00"
        data = {
            "end_date": date.today().isoformat(),
            "end_time": end_time,
            "games": [self.cafe_game1.cafe_game_id]
        }

        response = self.client.put(self.url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("end_time", response.data)
        self.table.refresh_from_db()
        self.assertEqual(self.table.status.name, 'در دسترس')

    def test_update_session_with_customers(self):
        now = timezone.now()
        customer_data = [
            {
                "name": "Alice",
                "join_time": now.isoformat(),
                "leave_time": (now + timedelta(hours=1)).isoformat()
            },
            {
                "name": "Bob",
                "join_time": now.isoformat(),
                "leave_time": (now + timedelta(hours=1, minutes=30)).isoformat()
            }
        ]
        data = {
            "end_date": date.today().isoformat(),
            "end_time": "22:00",
            "customers": customer_data,
            "games": [self.cafe_game1.cafe_game_id]
        }

        response = self.client.put(self.url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["customers"]), 2)
        self.assertEqual(response.data["customers"][0]["name"], "Alice")
