from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.utils import timezone
from datetime import timedelta

from cafe.models import Cafe, Table, TableStatus, CafeGame
from users.models import User
from games.models import Game
from reservations.models import Session, SessionCustomer, SessionGame


class SessionListAPITestCase(TestCase):
    def setUp(self):
        # Create a cafe and owner
        self.cafe = Cafe.objects.create(name="Cafe 1", address="Address 1", hourly_rate=15000)
        self.owner = User.objects.create_user(
            username="owner1",
            email="owner1@example.com",
            password="testpass123",
            cafe=self.cafe,
            role=User.Role.CAFE_OWNER
        )

        # Create table statuses
        self.available_status = TableStatus.objects.create(name="در دسترس")
        self.in_use_status = TableStatus.objects.create(name="در حال استفاده")

        # Create tables
        self.table1 = Table.objects.create(cafe=self.cafe, table_number=1, capacity=4, status=self.available_status)
        self.table2 = Table.objects.create(cafe=self.cafe, table_number=2, capacity=6, status=self.in_use_status)

        # Create games
        self.game1 = Game.objects.create(
            name="Game 1", year_published="2020",
            min_players=2, max_players=4, play_time_minutes=30, min_age=10
        )
        self.cafe_game1 = CafeGame.objects.create(cafe=self.cafe, game=self.game1, count=3, in_use=1)

        # Create sessions
        self.session1 = Session.objects.create(
            table=self.table1,
            start_time=timezone.now() - timedelta(hours=1)
        )
        self.session2 = Session.objects.create(
            table=self.table2,
            start_time=timezone.now() - timedelta(hours=2),
            end_time=timezone.now()
        )

        # Attach game and customer to session1
        SessionGame.objects.create(session=self.session1, cafe_game=self.cafe_game1)
        SessionCustomer.objects.create(session=self.session1, name="Ali", join_time=timezone.now() - timedelta(hours=1))

        # Authenticate client
        self.client = APIClient()
        self.client.force_authenticate(user=self.owner)

        # URL for session list endpoint
        self.url = reverse("sessions-list")  # Assumes you named the viewset "sessions"

    def test_get_session_list_success(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

        session_ids = [session["session_id"] for session in response.data]
        self.assertIn(self.session1.session_id, session_ids)
        self.assertIn(self.session2.session_id, session_ids)

    def test_get_sessions_unauthenticated(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_session_list_with_game_data(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        session = next(s for s in response.data if s["session_id"] == self.session1.session_id)
        self.assertIn("games", session)
        self.assertEqual(len(session["games"]), 1)
        self.assertEqual(session["games"][0]["name"], self.game1.name)  # <-- Fixed line

