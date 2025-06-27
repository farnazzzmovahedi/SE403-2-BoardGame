from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.contrib.auth import get_user_model
from datetime import timedelta
from django.utils import timezone

from cafe.models import Cafe, Table, TableStatus
from reservations.models import Session

User = get_user_model()


class ListSessionsByTableTests(APITestCase):
    def setUp(self):
        # Create a Cafe
        self.cafe = Cafe.objects.create(name="Test Cafe", hourly_rate=10.0)

        # Create a TableStatus (required for Table.status FK)
        self.status_available = TableStatus.objects.create(name='در دسترس')

        # Create a User linked to the Cafe
        self.user = User.objects.create_user(
            username='testuser',
            password='pass123',
            cafe=self.cafe  # Make sure User model has a 'cafe' field
        )

        # Create a Table in this Cafe with all required fields
        self.table = Table.objects.create(
            table_id=1,
            cafe=self.cafe,
            status=self.status_available,
            table_number=10,
            capacity=4
        )

        # Create active Sessions (end_time is null)
        self.session1 = Session.objects.create(
            table=self.table,
            start_time=timezone.now() - timedelta(hours=1),
            end_time=None
        )
        self.session2 = Session.objects.create(
            table=self.table,
            start_time=timezone.now() - timedelta(hours=2),
            end_time=None
        )

        # Use the correct reverse name based on your ViewSet action
        self.url = reverse('cafe-tables-list-sessions-by-table', kwargs={'pk': self.table.table_id})

        self.client = APIClient()

    def test_list_sessions_unauthenticated(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_sessions_user_without_cafe(self):
        self.client.force_authenticate(user=self.user)
        # Remove user's cafe association
        self.user.cafe = None
        self.user.save()

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)

    def test_list_sessions_table_not_found(self):
        self.client.force_authenticate(user=self.user)
        bad_url = reverse('cafe-tables-list-sessions-by-table', kwargs={'pk': 999})  # Non-existing table
        response = self.client.get(bad_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn('error', response.data)

    def test_list_sessions_success(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)
        self.assertGreaterEqual(len(response.data), 2)  # We created two active sessions

        for session_data in response.data:
            self.assertIn('start_time', session_data)
            self.assertIn('customers_num', session_data)
            self.assertIn('games', session_data)
