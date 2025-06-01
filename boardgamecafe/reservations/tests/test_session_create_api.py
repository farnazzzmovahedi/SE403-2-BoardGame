from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.utils import timezone
from datetime import timedelta, date

from cafe.models import Cafe, Table, TableStatus, CafeGame
from users.models import User
from games.models import Game

class SessionCreateAPITestCase(TestCase):
    def setUp(self):
        # Create test cafe
        self.cafe = Cafe.objects.create(
            name="Test Cafe",
            address="123 Test St",
            hourly_rate=20000
        )

        # Create test user
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpass123",
            cafe=self.cafe,
            role=User.Role.CAFE_OWNER
        )

        # Create table statuses
        self.available_status = TableStatus.objects.create(name='در دسترس')
        self.in_use_status = TableStatus.objects.create(name='در حال استفاده')
        self.reserved_status = TableStatus.objects.create(name='رزرو شده')

        # Create test table
        self.table = Table.objects.create(
            cafe=self.cafe,
            table_number=1,
            capacity=4,
            status=self.available_status
        )

        # Create test game
        self.game = Game.objects.create(
            name="Test Game",
            year_published="2022",
            min_players=2,
            max_players=4,
            play_time_minutes=60,
            min_age=12,
            users_rated=10,
            rating_average=4.5,
            bgg_rank=10,
            complexity_average="medium",
            owned_users=5,
            mechanics=["Strategy"],
            domains=["Board Games"],
            description="A sample game for testing."
        )

        # Assign game to cafe via CafeGame
        CafeGame.objects.create(
            cafe=self.cafe,
            game=self.game,
            count=2,
            in_use=0
        )


        # Set up API client
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.url = reverse("sessions-list")

        # Valid session times
        self.start_time = timezone.now() + timedelta(hours=1)

    def test_create_session_success(self):
        data = {
            "table_id": self.table.table_id,
            "start_date": date.today().isoformat(),
            "start_time": self.start_time.strftime("%H:%M"),
            "customer_count": 3,
            "games": [self.game.game_id]
        }
        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["table_id"], self.table.table_id)
        self.assertEqual(response.data["games"][0]["game_name"], self.game.name)
        self.assertIsNone(response.data.get("end_time"))

    def test_create_session_with_end_time_should_fail(self):
        data = {
            "table_id": self.table.table_id,
            "start_date": date.today().isoformat(),
            "start_time": self.start_time.strftime("%H:%M"),
            "customer_count": 3,
            "games": [self.game.game_id],
            "end_time": (self.start_time + timedelta(hours=2)).strftime("%H:%M")
        }
        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("end_time", response.data)

    def test_create_session_missing_table(self):
        data = {
            "start_date": date.today().isoformat(),
            "start_time": self.start_time.strftime("%H:%M"),
            "customer_count": 2,
            "games": [self.game.game_id]
        }
        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("table_id", response.data)

    def test_create_session_unauthenticated(self):
        self.client.force_authenticate(user=None)
        data = {
            "table_id": self.table.table_id,
            "start_date": date.today().isoformat(),
            "start_time": self.start_time.strftime("%H:%M"),
            "customer_count": 2,
            "games": [self.game.game_id]
        }
        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_session_invalid_table_id(self):
        data = {
            "table_id": 9999,
            "start_date": date.today().isoformat(),
            "start_time": self.start_time.strftime("%H:%M"),
            "customer_count": 3,
            "games": [self.game.game_id]
        }
        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("table_id", response.data)

    def test_create_session_with_invalid_or_missing_fields(self):
        data = {
            "table_id": self.table.table_id,
            "start_date": "",  # invalid
            "start_time": "25:99",  # invalid
            "customer_count": -1,  # invalid
            "games": [self.game.game_id]  # nonexistent game
        }
        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("start_date", response.data)
        self.assertIn("start_time", response.data)
        self.assertIn("customer_count", response.data)

    def test_table_status_changes_to_in_use_on_session_creation(self):
        data = {
            "table_id": self.table.table_id,
            "start_date": timezone.now().date().isoformat(),
            "start_time": self.start_time.strftime("%H:%M"),
            "customer_count": 3,
            "games": [self.game.game_id]
        }

        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Refresh the table from the DB
        self.table.refresh_from_db()

        # Check that status has changed to 'در حال استفاده'
        self.assertEqual(self.table.status.name, 'در حال استفاده')
