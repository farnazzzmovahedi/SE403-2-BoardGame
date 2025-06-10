from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from users.models import User
from cafe.models import Cafe

class EmployeeRemoveAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()

        # Create test cafe
        self.cafe = Cafe.objects.create(
            name="Test Cafe",
            address="123 Test Street",
            hourly_rate=10000
        )

        # Create cafe owner with email
        self.owner = User.objects.create_user(
            username="owner",
            email="owner@example.com",
            password="password123",
            role=User.Role.CAFE_OWNER,
            cafe=self.cafe
        )

        # Create employee with email
        self.employee = User.objects.create_user(
            username="employee1",
            email="employee1@example.com",
            password="password123",
            role=User.Role.EMPLOYEE,
            cafe=self.cafe
        )

        # Authenticate as cafe owner
        self.client.force_authenticate(user=self.owner)

    def test_remove_employee(self):
        url = reverse("employee-detail", kwargs={"pk": self.employee.pk})
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(User.objects.filter(pk=self.employee.pk).exists())
