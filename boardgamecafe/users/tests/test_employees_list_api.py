from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from users.models import User
from cafe.models import Cafe


class EmployeeListAPITest(APITestCase):
    def setUp(self):
        self.cafe = Cafe.objects.create(name="Test Cafe", hourly_rate=20000)
        self.owner = User.objects.create_user(
            username="owner",
            email="owner@test.com",
            password="password123",
            role=User.Role.CAFE_OWNER,
            cafe=self.cafe
        )
        self.employee1 = User.objects.create_user(
            username="employee1",
            email="employee1@test.com",
            password="password123",
            role=User.Role.EMPLOYEE,
            cafe=self.cafe
        )
        self.employee2 = User.objects.create_user(
            username="employee2",
            email="employee2@test.com",
            password="password123",
            role=User.Role.EMPLOYEE,
            cafe=self.cafe
        )
        other_cafe = Cafe.objects.create(name="Other Cafe", hourly_rate=15000)
        self.other_employee = User.objects.create_user(
            username="other_employee",
            email="other_employee@test.com",
            password="password123",
            role=User.Role.EMPLOYEE,
            cafe=other_cafe
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.owner)

    def test_get_employee_list(self):
        url = reverse('employee-list')  # Adjust route name if needed
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.json()
        self.assertEqual(len(data), 2)
        usernames = {user['username'] for user in data}
        self.assertIn(self.employee1.username, usernames)
        self.assertIn(self.employee2.username, usernames)
        self.assertNotIn(self.other_employee.username, usernames)
