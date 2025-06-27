from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.contrib.auth import get_user_model

from cafe.models import Cafe

User = get_user_model()


from users.models import User  # ✅ import User model with Role enum

class UpdateHourlyRateTests(APITestCase):
    def setUp(self):
        self.cafe = Cafe.objects.create(name="Test Cafe", hourly_rate=10000.0)

        self.user = User.objects.create_user(
            username='testuser',
            password='pass123',
            cafe=self.cafe,
            role=User.Role.CAFE_OWNER  # ✅ Must match permission logic exactly
        )

        self.client = APIClient()
        self.url = reverse('cafe-update-hourly-rate')

    def test_update_hourly_rate_unauthenticated(self):
        response = self.client.put(self.url, {'hourly_rate': 15000.0}, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_update_hourly_rate_missing_field(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.put(self.url, {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'hourly_rate الزامی است')

    def test_update_hourly_rate_invalid_type(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.put(self.url, {'hourly_rate': 'not-a-number'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'مقدار hourly_rate نامعتبر است')

    def test_update_hourly_rate_success(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.put(self.url, {'hourly_rate': 18000.0}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['hourly_rate'], 18000.0)
        self.cafe.refresh_from_db()
        self.assertEqual(self.cafe.hourly_rate, 18000.0)

    def test_update_hourly_rate_user_without_cafe(self):
        self.user.cafe = None
        self.user.save()
        self.client.force_authenticate(user=self.user)
        response = self.client.put(self.url, {'hourly_rate': 15000.0}, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'کافه‌ای برای این کاربر یافت نشد')
