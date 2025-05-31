from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from users.models import User


class ChangePasswordViewTest(TestCase):
    def setUp(self):
        # Create test user
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="oldpassword123"
        )

        # Setup API client
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
        self.url = reverse('change-password')  # استفاده از نام درست URL

    def test_change_password_success(self):
        """تست تغییر رمز عبور با داده‌های معتبر"""
        data = {
            'old_password': 'oldpassword123',
            'new_password': 'newpassword123',
            'confirm_new_password': 'newpassword123'
        }
        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['detail'], 'رمز عبور شما ویرایش شد.')

        # بررسی اینکه رمز عبور جدید به درستی تنظیم شده است
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('newpassword123'))

    def test_change_password_invalid_old_password(self):
        """تست خطا در صورت اشتباه بودن رمز عبور قدیمی"""
        data = {
            'old_password': 'wrongpassword',
            'new_password': 'newpassword123',
            'confirm_new_password': 'newpassword123'
        }
        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('old_password', response.data)
        self.assertEqual(response.data['old_password'][0], 'Old password is not correct')

    def test_change_password_mismatch_confirmation(self):
        """تست خطا در صورت عدم تطابق رمز عبور جدید و تأیید آن"""
        data = {
            'old_password': 'oldpassword123',
            'new_password': 'newpassword123',
            'confirm_new_password': 'differentpassword123'
        }
        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('confirm_new_password', response.data)
        self.assertEqual(response.data['confirm_new_password'][0], 'Password confirmation does not match')

    def test_change_password_unauthenticated(self):
        """تست خطا در صورت عدم احراز هویت کاربر"""
        self.client.force_authenticate(user=None)  # حذف احراز هویت
        data = {
            'old_password': 'oldpassword123',
            'new_password': 'newpassword123',
            'confirm_new_password': 'newpassword123'
        }
        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
