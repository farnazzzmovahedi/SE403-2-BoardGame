from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
from users.models import User
from cafe.models import Cafe, Table, TableStatus
from reservations.models import Reservation, ReservationStatus


class ReservationsCreateAPITestCase(TestCase):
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
        self.reserved_status = TableStatus.objects.create(name='رزرو شده')

        # Create reservation status
        self.reservation_status = ReservationStatus.objects.create(name='رزرو شده')

        # Create test table
        self.table = Table.objects.create(
            cafe=self.cafe,
            table_number=1,
            capacity=4,
            status=self.available_status
        )

        # Setup API client
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        # Setup valid reservation data
        self.valid_reservation_data = {
            'table_id': self.table.table_id,
            'customer_name': 'John Doe',
            'customer_phone': '1234567890',
            'start_time': timezone.localtime(timezone.now()) + timedelta(hours=1),
            'end_time': timezone.localtime(timezone.now()) + timedelta(hours=3),
            'number_of_people': 2
        }

    def test_create_reservation_success(self):
        """Test successful creation of a reservation"""
        url = reverse('reservations-list')
        response = self.client.post(url, self.valid_reservation_data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Check if reservation was created
        self.assertTrue(Reservation.objects.filter(
            table=self.table,
            customer_name=self.valid_reservation_data['customer_name']
        ).exists())

        # Check if table status was updated
        self.table.refresh_from_db()
        self.assertEqual(self.table.status.name, 'رزرو شده')

        # Verify response data
        self.assertIn('reservation_id', response.data)
        self.assertEqual(response.data['customer_name'], self.valid_reservation_data['customer_name'])
        self.assertEqual(response.data['customer_phone'], self.valid_reservation_data['customer_phone'])
        self.assertEqual(response.data['number_of_people'], self.valid_reservation_data['number_of_people'])
        self.assertEqual(response.data['status'], 'رزرو شده')

    def test_create_reservation_missing_required_fields(self):
        """Test reservation creation with missing required fields"""
        url = reverse('reservations-list')
        
        # Test each required field
        required_fields = ['table_id', 'customer_name', 'customer_phone', 'start_time', 'number_of_people']
        for field in required_fields:
            invalid_data = self.valid_reservation_data.copy()
            del invalid_data[field]
            response = self.client.post(url, invalid_data, format='json')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_reservation_invalid_table(self):
        """Test reservation creation with invalid table ID"""
        url = reverse('reservations-list')
        invalid_data = self.valid_reservation_data.copy()
        invalid_data['table_id'] = 99999  # Non-existent table ID
        response = self.client.post(url, invalid_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('table_id', response.data)

    def test_create_reservation_table_already_reserved(self):
        """Test reservation creation for an already reserved table"""
        # First create a reservation
        url = reverse('reservations-list')
        self.client.post(url, self.valid_reservation_data, format='json')

        # Try to create another reservation for the same table
        response = self.client.post(url, self.valid_reservation_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_reservation_unauthorized(self):
        """Test reservation creation without authentication"""
        self.client.force_authenticate(user=None)
        url = reverse('reservations-list')
        response = self.client.post(url, self.valid_reservation_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_reservation_no_cafe(self):
        """Test reservation creation when user has no associated cafe"""
        user_no_cafe = User.objects.create_user(
            username="nocafe",
            email="nocafe@example.com",
            password="testpass123",
            role=User.Role.CAFE_OWNER
        )
        
        self.client.force_authenticate(user=user_no_cafe)
        url = reverse('reservations-list')
        response = self.client.post(url, self.valid_reservation_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], "User is not associated with any cafe")

    def test_create_reservation_invalid_time_range(self):
        """Test reservation creation with invalid time range"""
        url = reverse('reservations-list')
        
        # Test end time before start time
        invalid_data = self.valid_reservation_data.copy()
        invalid_data['start_time'] = timezone.localtime(timezone.now()) + timedelta(hours=3)
        invalid_data['end_time'] = timezone.localtime(timezone.now()) + timedelta(hours=1)
        response = self.client.post(url, invalid_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        # Test start time in the past
        invalid_data = self.valid_reservation_data.copy()
        invalid_data['start_time'] = timezone.localtime(timezone.now()) - timedelta(hours=1)
        response = self.client.post(url, invalid_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST) 