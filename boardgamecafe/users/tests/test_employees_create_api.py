from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from users.models import User
from cafe.models import Cafe


class EmployeeCreateAPITest(APITestCase):
    def setUp(self):
        self.cafe = Cafe.objects.create(name="Test Cafe", hourly_rate=20000)

        self.owner = User.objects.create_user(
            username="owner",
            email="owner@test.com",
            password="password123",
            role=User.Role.CAFE_OWNER,
            cafe=self.cafe
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.owner)

        self.url = reverse("employee-list")

    def test_create_employee_successfully(self):
        payload = {
            "username": "new_employee",
            "email": "new_employee@example.com",
            "password": "securepassword",
            "first_name": "Ali",
            "last_name": "Rezaei"
        }

        response = self.client.post(self.url, payload, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["username"], payload["username"])
        self.assertEqual(response.data["email"], payload["email"])
        self.assertEqual(response.data["first_name"], payload["first_name"])
        self.assertEqual(response.data["last_name"], payload["last_name"])
        self.assertEqual(response.data["role"], User.Role.EMPLOYEE)

        # Ensure it's actually created in DB
        created_user = User.objects.get(username=payload["username"])
        self.assertEqual(created_user.role, User.Role.EMPLOYEE)
        self.assertEqual(created_user.cafe, self.cafe)

    def test_create_employee_invalid_email(self):
        payload = {
            "username": "bad_employee",
            "email": "invalid-email",
            "password": "securepassword",
            "first_name": "Ali",
            "last_name": "Rezaei"
        }

        response = self.client.post(self.url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.data)

    def test_create_employee_missing_fields(self):
        payload = {
            "username": "incomplete"
            # missing email, password, first_name, last_name
        }

        response = self.client.post(self.url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.data)
        self.assertIn("password", response.data)
        self.assertIn("first_name", response.data)
        self.assertIn("last_name", response.data)
