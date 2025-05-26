from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
from users.models import User
from cafe.models import Cafe, Table, TableStatus
from reservations.models import Reservation, ReservationStatus


class ReservationsDeleteAPITestCase(TestCase):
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
            status=self.reserved_status
        )

        # Create test reservation
        self.reservation = Reservation.objects.create(
            table=self.table,
            customer_name="John Doe",
            customer_phone="1234567890",
            start_time=timezone.localtime(timezone.now()) + timedelta(hours=1),
            end_time=timezone.localtime(timezone.now()) + timedelta(hours=3),
            number_of_people=2,
            status=self.reservation_status
        )

        # Setup API client
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_delete_reservation_success(self):
        """Test successful deletion of a reservation"""
        url = reverse('reservations-detail', kwargs={'pk': self.reservation.reservation_id})
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        
        # Verify reservation was deleted
        self.assertFalse(Reservation.objects.filter(reservation_id=self.reservation.reservation_id).exists())
        
        # Verify table status was updated back to available
        self.table.refresh_from_db()
        self.assertEqual(self.table.status.name, 'در دسترس')

    def test_delete_reservation_not_found(self):
        """Test deleting a non-existent reservation"""
        url = reverse('reservations-detail', kwargs={'pk': 99999})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_reservation_unauthorized(self):
        """Test deleting reservation without authentication"""
        self.client.force_authenticate(user=None)
        url = reverse('reservations-detail', kwargs={'pk': self.reservation.reservation_id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_delete_reservation_no_cafe(self):
        """Test deleting reservation when user has no associated cafe"""
        user_no_cafe = User.objects.create_user(
            username="nocafe",
            email="nocafe@example.com",
            password="testpass123",
            role=User.Role.CAFE_OWNER
        )
        
        self.client.force_authenticate(user=user_no_cafe)
        url = reverse('reservations-detail', kwargs={'pk': self.reservation.reservation_id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], "User is not associated with any cafe")

    def test_delete_reservation_wrong_cafe(self):
        """Test deleting reservation from a different cafe"""
        # Create another cafe and user
        other_cafe = Cafe.objects.create(
            name="Other Cafe",
            address="456 Other St",
            hourly_rate=25000
        )
        
        other_user = User.objects.create_user(
            username="otheruser",
            email="other@example.com",
            password="testpass123",
            cafe=other_cafe,
            role=User.Role.CAFE_OWNER
        )
        
        self.client.force_authenticate(user=other_user)
        url = reverse('reservations-detail', kwargs={'pk': self.reservation.reservation_id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND) 