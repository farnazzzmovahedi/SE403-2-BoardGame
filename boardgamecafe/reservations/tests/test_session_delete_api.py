from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.utils import timezone
from datetime import timedelta

from reservations.models import Session
from cafe.models import Cafe, Table, TableStatus
from users.models import User


class SessionDeleteAPITestCase(TestCase):
    def setUp(self):
        # Create a cafe and its owner
        self.cafe = Cafe.objects.create(name="Delete Cafe", address="Addr", hourly_rate=15000)
        self.owner = User.objects.create_user(
            username="owner", email="owner@gmail.com", password="pass1234",
            cafe=self.cafe, role=User.Role.CAFE_OWNER
        )

        # Create table status and a table
        self.available_status = TableStatus.objects.create(name='در دسترس')
        self.table = Table.objects.create(cafe=self.cafe, table_number=1, capacity=4, status=self.available_status)
        # Create table statuses


        # Create a session
        self.session = Session.objects.create(table=self.table, start_time=timezone.now() - timedelta(hours=1))

        # Authenticate API client
        self.client = APIClient()
        self.client.force_authenticate(user=self.owner)

        # Session delete endpoint URL
        self.url = reverse("sessions-detail", args=[self.session.session_id])

    def test_delete_session_success(self):
        """Cafe owner should be able to successfully delete a session."""
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Session.objects.filter(session_id=self.session.session_id).exists())

    def test_delete_session_not_found(self):
        """Should return 404 if session does not exist."""
        wrong_url = reverse("sessions-detail", args=[9999])
        response = self.client.delete(wrong_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_session_unauthenticated(self):
        """Should return 401 if user is not authenticated."""
        self.client.force_authenticate(user=None)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
