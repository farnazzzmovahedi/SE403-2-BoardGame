from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
from users.models import User
from cafe.models import Cafe, Table, TableStatus
from reservations.models import Reservation, ReservationStatus


class ReservationsUpdateAPITestCase(TestCase):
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

        # Create reservation statuses
        self.reservation_status = ReservationStatus.objects.create(name='رزرو شده')
        self.completed_status = ReservationStatus.objects.create(name='تکمیل شده')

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

        # Create test reservation
        self.reservation = Reservation.objects.create(
            table=self.table1,
            customer_name="John Doe",
            customer_phone="1234567890",
            start_time=timezone.now() + timedelta(hours=1),
            end_time=timezone.now() + timedelta(hours=3),
            number_of_people=2,
            status=self.reservation_status
        )

        # Setup API client
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        # Setup valid update data
        self.valid_update_data = {
            'customer_name': 'Jane Smith',
            'customer_phone': '0987654321',
            'start_time': timezone.now() + timedelta(hours=2),
            'end_time': timezone.now() + timedelta(hours=4),
            'number_of_people': 3,
            'table_id': self.table2.table_id
        }

    def test_update_reservation_success(self):
        """Test successful update of a reservation"""
        url = reverse('reservations-detail', kwargs={'pk': self.reservation.reservation_id})
        response = self.client.put(url, self.valid_update_data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Refresh reservation from database
        self.reservation.refresh_from_db()
        
        # Verify updated fields
        self.assertEqual(self.reservation.customer_name, self.valid_update_data['customer_name'])
        self.assertEqual(self.reservation.customer_phone, self.valid_update_data['customer_phone'])
        self.assertEqual(self.reservation.number_of_people, self.valid_update_data['number_of_people'])
        self.assertEqual(self.reservation.table, self.table2)

        # Verify response data
        self.assertEqual(response.data['customer_name'], self.valid_update_data['customer_name'])
        self.assertEqual(response.data['customer_phone'], self.valid_update_data['customer_phone'])
        self.assertEqual(response.data['number_of_people'], self.valid_update_data['number_of_people'])
        self.assertEqual(response.data['table_number'], str(self.table2.table_number))

    def test_update_reservation_not_found(self):
        """Test updating a non-existent reservation"""
        url = reverse('reservations-detail', kwargs={'pk': 99999})
        response = self.client.put(url, self.valid_update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_reservation_invalid_table(self):
        """Test updating reservation with invalid table ID"""
        url = reverse('reservations-detail', kwargs={'pk': self.reservation.reservation_id})
        invalid_data = self.valid_update_data.copy()
        invalid_data['table_id'] = 99999
        response = self.client.put(url, invalid_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('table_id', response.data)

    def test_update_reservation_table_already_reserved(self):
        """Test updating reservation to an already reserved table"""
        # First create another reservation for table2
        Reservation.objects.create(
            table=self.table2,
            customer_name="Another Customer",
            customer_phone="5555555555",
            start_time=timezone.now() + timedelta(hours=2),
            end_time=timezone.now() + timedelta(hours=4),
            number_of_people=4,
            status=self.reservation_status
        )

        # Try to update our reservation to use table2
        url = reverse('reservations-detail', kwargs={'pk': self.reservation.reservation_id})
        response = self.client.put(url, self.valid_update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_reservation_unauthorized(self):
        """Test updating reservation without authentication"""
        self.client.force_authenticate(user=None)
        url = reverse('reservations-detail', kwargs={'pk': self.reservation.reservation_id})
        response = self.client.put(url, self.valid_update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_update_reservation_no_cafe(self):
        """Test updating reservation when user has no associated cafe"""
        user_no_cafe = User.objects.create_user(
            username="nocafe",
            email="nocafe@example.com",
            password="testpass123",
            role=User.Role.CAFE_OWNER
        )
        
        self.client.force_authenticate(user=user_no_cafe)
        url = reverse('reservations-detail', kwargs={'pk': self.reservation.reservation_id})
        response = self.client.put(url, self.valid_update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], "User is not associated with any cafe")

    def test_update_reservation_invalid_time_range(self):
        """Test updating reservation with invalid time range"""
        url = reverse('reservations-detail', kwargs={'pk': self.reservation.reservation_id})
        
        # Test end time before start time
        invalid_data = self.valid_update_data.copy()
        invalid_data['start_time'] = timezone.now() + timedelta(hours=3)
        invalid_data['end_time'] = timezone.now() + timedelta(hours=1)
        response = self.client.put(url, invalid_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        # Test start time in the past
        invalid_data = self.valid_update_data.copy()
        invalid_data['start_time'] = timezone.now() - timedelta(hours=1)
        response = self.client.put(url, invalid_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_reservation_status(self):
        """Test updating reservation status"""
        url = reverse('reservations-detail', kwargs={'pk': self.reservation.reservation_id})
        update_data = {'status': 'تکمیل شده'}
        response = self.client.put(url, update_data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.reservation.refresh_from_db()
        self.assertEqual(self.reservation.status.name, 'تکمیل شده')
        self.assertEqual(response.data['status'], 'تکمیل شده')
        