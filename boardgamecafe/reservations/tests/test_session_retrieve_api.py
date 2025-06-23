from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.utils import timezone
from datetime import timedelta

from reservations.models import Session, SessionCustomer, SessionGame
from cafe.models import Cafe, Table, TableStatus, CafeGame
from users.models import User
from games.models import Game


class SessionRetrieveAPITestCase(TestCase):
    def setUp(self):
        # Create a cafe and its owner
        self.cafe = Cafe.objects.create(name="Retrieve Cafe", address="Addr", hourly_rate=15000)
        self.owner = User.objects.create_user(
            username="owner", email="owner@gmail.com", password="pass1234",
            cafe=self.cafe, role=User.Role.CAFE_OWNER
        )

        # Create table statuses and a table
        self.status_free = TableStatus.objects.create(name="در دسترس")
        self.status_inuse = TableStatus.objects.create(name="در حال استفاده")
        self.table = Table.objects.create(cafe=self.cafe, table_number=1, capacity=4, status=self.status_inuse)

        # Create a game and assign it to the cafe
        self.game = Game.objects.create(name="Azul", year_published="2018", min_players=2, max_players=4)
        self.cafe_game = CafeGame.objects.create(cafe=self.cafe, game=self.game, count=2, in_use=1)

        # Create a session and link it to a game and customer
        self.session = Session.objects.create(table=self.table, start_time=timezone.now() - timedelta(hours=1))
        SessionGame.objects.create(session=self.session, cafe_game=self.cafe_game)
        SessionCustomer.objects.create(session=self.session, name="Ali", join_time=timezone.now())

        # Authenticate API client
        self.client = APIClient()
        self.client.force_authenticate(user=self.owner)

        self.url = reverse("sessions-detail", args=[self.session.session_id])

    def test_retrieve_session_success(self):
        """Cafe owner should be able to retrieve session details."""
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["session_id"], self.session.session_id)
        self.assertEqual(resp.data["table_number"], self.table.table_number)
        # Should return one customer and one game
        self.assertEqual(len(resp.data["customers"]), 1)
        self.assertEqual(resp.data["customers"][0]["name"], "Ali")
        self.assertEqual(resp.data["games"][0]["name"], "Azul")

    def test_retrieve_session_not_found(self):
        """Should return 404 if session ID does not exist."""
        wrong_url = reverse("sessions-detail", args=[9999])
        resp = self.client.get(wrong_url)
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_retrieve_session_unauthenticated(self):
        """Should return 401 if the user is not authenticated."""
        self.client.force_authenticate(user=None)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)
