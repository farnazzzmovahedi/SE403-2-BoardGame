from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from users.models import User
from cafe.models import Cafe, Table, TableStatus


class TablesListAPITestCase(TestCase):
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

        # Setup API client
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_list_tables(self):
        """Test retrieving list of all tables"""
        url = reverse('cafe-tables-list')
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)  # Should return all tables
        
        # Verify table details
        table_numbers = [table['table_number'] for table in response.data]
        self.assertIn(self.table1.table_number, table_numbers)
        self.assertIn(self.table2.table_number, table_numbers)

    def test_list_tables_unauthorized(self):
        """Test retrieving tables without authentication"""
        self.client.force_authenticate(user=None)
        url = reverse('cafe-tables-list')
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_table_details_in_response(self):
        """Test that table details are correctly included in the response"""
        url = reverse('cafe-tables-list')
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        table = response.data[0]

        # Check all required fields are present
        required_fields = [
            'table_id', 'table_number', 'capacity', 'status'
        ]
        for field in required_fields:
            self.assertIn(field, table)

        # Verify some specific values
        self.assertEqual(table['table_number'], 1)
        self.assertEqual(table['capacity'], 4)
        self.assertEqual(table['status'], 'در دسترس')

    def test_list_tables_no_cafe(self):
        """Test retrieving tables when user has no associated cafe"""
        # Create a user without a cafe
        user_no_cafe = User.objects.create_user(
            username="nocafe",
            email="nocafe@example.com",
            password="testpass123",
            role=User.Role.CAFE_OWNER
        )
        
        self.client.force_authenticate(user=user_no_cafe)
        url = reverse('cafe-tables-list')
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data['error'], "کافه‌ای برای این کاربر ثبت نشده است.") 