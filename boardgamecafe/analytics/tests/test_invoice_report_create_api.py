from django.utils import timezone
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from datetime import timedelta

from billings.models import Invoice
from cafe.models import Cafe, Table, TableStatus
from users.models import User
from reservations.models import Session


class InvoiceReportCreateAPITestCase(APITestCase):
    def setUp(self):
        # Create Cafe
        self.cafe = Cafe.objects.create(name="Test Cafe", address="123 Test St", hourly_rate=10000)

        # Create User with role CAFE_OWNER
        self.user = User.objects.create_user(
            username="owner",
            email="owner@example.com",
            password="testpass",
            cafe=self.cafe,
            role=User.Role.CAFE_OWNER
        )

        # Create TableStatus to avoid foreign key error
        self.available_status = TableStatus.objects.create(name='در دسترس')

        # Create Table with valid status
        self.table = Table.objects.create(
            cafe=self.cafe,
            table_number=1,
            capacity=4,
            status=self.available_status
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        # Create Sessions and Invoices
        now = timezone.now()
        for i in range(3):
            session = Session.objects.create(
                table=self.table,
                start_time=now - timedelta(days=i * 30),
                end_time=now - timedelta(days=(i * 30 - 1))
            )
            Invoice.objects.create(
                session=session,
                total_amount=100000 + i * 10000,
                total_amount_discounted=90000 + i * 10000
            )

        self.url = reverse('invoice-reports-list')

    def test_weekly_report_success(self):
        data = {
            "start_date": (timezone.now() - timedelta(days=90)).isoformat(),
            "end_date": timezone.now().isoformat(),
            "period_type": "weekly"
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("reports", response.data)
        self.assertIn("grand_total", response.data)

    def test_monthly_report_success(self):
        data = {
            "start_date": (timezone.now() - timedelta(days=90)).isoformat(),
            "end_date": timezone.now().isoformat(),
            "period_type": "monthly"
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("reports", response.data)

    def test_yearly_report_success(self):
        data = {
            "start_date": (timezone.now() - timedelta(days=365)).isoformat(),
            "end_date": timezone.now().isoformat(),
            "period_type": "yearly"
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("reports", response.data)

    def test_missing_fields(self):
        data = {
            "start_date": timezone.now().isoformat()
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_date_format(self):
        data = {
            "start_date": "not-a-date",
            "end_date": "also-not-a-date",
            "period_type": "weekly"
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
