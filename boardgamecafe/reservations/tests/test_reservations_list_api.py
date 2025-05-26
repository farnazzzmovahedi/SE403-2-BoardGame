from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
from users.models import User
from cafe.models import Cafe, Table, TableStatus
from reservations.models import Reservation, ReservationStatus


class ReservationsListAPITestCase(TestCase):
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

        # Create table status
        self.available_status = TableStatus.objects.create(name='در دسترس')
        self.reserved_status = TableStatus.objects.create(name='رزرو شده')

        # Create reservation status
        self.reservation_status = ReservationStatus.objects.create(name='رزرو شده')

        # Create test tables
        self.table1 = Table.objects.create(
            cafe=self.cafe,
            table_number=1,
            capacity=4,
            status=self.available_status
        )

        self.table2 = Table.objects.create(
            cafe=self.cafe,
            table_number=2,
            capacity=6,
            status=self.available_status
        )

        # Create test reservations
        self.reservation1 = Reservation.objects.create(
            table=self.table1,
            customer_name="John Doe",
            customer_phone="1234567890",
            start_time=timezone.localtime(timezone.now()) + timedelta(hours=1),
            end_time=timezone.localtime(timezone.now()) + timedelta(hours=3),
            number_of_people=2,
            status=self.reservation_status
        )

        self.reservation2 = Reservation.objects.create(
            table=self.table2,
            customer_name="Jane Smith",
            customer_phone="0987654321",
            start_time=timezone.localtime(timezone.now()) + timedelta(hours=2),
            end_time=timezone.localtime(timezone.now()) + timedelta(hours=4),
            number_of_people=4,
            status=self.reservation_status
        )

        # Setup API client
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_list_reservations_success(self):
        """Test successful retrieval of reservations list"""
        url = reverse('reservations-list')
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)  # Should return all reservations

        # Verify reservation details
        reservation_data = response.data[0]
        self.assertIn('reservation_id', reservation_data)
        self.assertIn('customer_name', reservation_data)
        self.assertIn('customer_phone', reservation_data)
        self.assertIn('number_of_people', reservation_data)
        self.assertIn('status', reservation_data)
        self.assertIn('table_number', reservation_data)
        self.assertIn('start_date', reservation_data)
        self.assertIn('start_clock', reservation_data)
        self.assertIn('end_date', reservation_data)
        self.assertIn('end_clock', reservation_data)

    def test_list_reservations_unauthorized(self):
        """Test retrieving reservations without authentication"""
        self.client.force_authenticate(user=None)
        url = reverse('reservations-list')
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_reservations_no_cafe(self):
        """Test retrieving reservations when user has no associated cafe"""
        user_no_cafe = User.objects.create_user(
            username="nocafe",
            email="nocafe@example.com",
            password="testpass123",
            role=User.Role.CAFE_OWNER
        )
        
        self.client.force_authenticate(user=user_no_cafe)
        url = reverse('reservations-list')
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], "User is not associated with any cafe")

    def test_list_reservations_empty(self):
        """Test retrieving reservations when there are none"""
        # Delete all reservations
        Reservation.objects.all().delete()
        
        url = reverse('reservations-list')
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data['error'], "No reservations found for your cafe.") 