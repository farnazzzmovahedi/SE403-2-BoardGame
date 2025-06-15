from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status

from reservations.models import ReservationStatus, Reservation
from users.models import User
from cafe.models import Cafe, Table, TableStatus
from django.utils.timezone import now, timedelta


class UpcomingReservationAPITestCase(TestCase):
    def setUp(self):
        # Create test cafe
        self.cafe = Cafe.objects.create(
            name="Test Cafe",
            address="123 Test St",
            hourly_rate=25000
        )

        # Create user with cafe
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpass123",
            cafe=self.cafe,
            role=User.Role.CAFE_OWNER
        )

        # Create table status and table
        self.available_status = TableStatus.objects.create(name="در دسترس")
        self.table = Table.objects.create(
            cafe=self.cafe,
            table_number=1,
            capacity=4,
            status=self.available_status
        )

        # Create reservation status
        self.reserved_status = ReservationStatus.objects.create(name="رزرو شده")

        # API client
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_upcoming_reservation_exists(self):
        """Test retrieving upcoming reservation when one exists"""
        Reservation.objects.create(
            table=self.table,
            customer_name="Alice",
            customer_phone="09121234567",
            start_time=now() + timedelta(days=1),
            end_time=now() + timedelta(days=1, hours=2),
            number_of_people=2,
            status=self.reserved_status
        )

        url = reverse('cafe-tables-upcoming-reservations', kwargs={'pk': self.table.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['customer_name'], "Alice")
        self.assertIn('start_date', response.data)
        self.assertIn('end_date', response.data)
        self.assertEqual(response.data['status'], "رزرو شده")

    def test_no_upcoming_reservation_returns_null(self):
        """Test when no upcoming reservation exists for table"""
        url = reverse('cafe-tables-upcoming-reservations', kwargs={'pk': self.table.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, None)

    def test_table_not_found(self):
        """Test 404 when table does not exist"""
        url = reverse('cafe-tables-upcoming-reservations', kwargs={'pk': 999})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data['error'], "میزی با این مشخصات یافت نشد.")

    def test_user_without_cafe(self):
        """Test 400 when user has no associated cafe"""
        user_without_cafe = User.objects.create_user(
            username="nocafe",
            email="nocafe@example.com",
            password="testpass123",
            role=User.Role.CAFE_OWNER
        )
        self.client.force_authenticate(user=user_without_cafe)

        url = reverse('cafe-tables-upcoming-reservations', kwargs={'pk': self.table.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], "کافه‌ای برای این کاربر ثبت نشده است.")
