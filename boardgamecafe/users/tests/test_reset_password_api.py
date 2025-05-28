from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from users.models import User
from django.core.mail import outbox
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
import time


class PasswordResetViewTest(TestCase):
    def setUp(self):
        # Create test user
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpass123"
        )

        # Setup API client
        self.client = APIClient()
        self.request_url = reverse('password-reset-request')
        self.uidb64 = urlsafe_base64_encode(force_bytes(self.user.user_id))
        self.token = default_token_generator.make_token(self.user)
        self.confirm_url = reverse('password-reset-confirm', kwargs={'uidb64': self.uidb64, 'token': self.token})

    def test_password_reset_request_success(self):
        """تست ارسال درخواست بازنشانی رمز عبور با ایمیل معتبر"""
        data = {'email': 'test@example.com'}
        response = self.client.post(self.request_url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['detail'], 'Password reset email has been sent.')
        time.sleep(10)
        self.assertEqual(len(outbox), 1)  # بررسی اینکه ایمیل ارسال شده است
        self.assertIn('Password Reset Request', outbox[0].subject)
        self.assertIn('reset-password', outbox[0].body)  # بررسی وجود لینک بازنشانی در ایمیل

    def test_password_reset_request_invalid_email(self):
        """تست خطا در صورت ارسال ایمیل ناموجود"""
        data = {'email': 'nonexistent@example.com'}
        response = self.client.post(self.request_url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data['detail'], 'User with this email does not exist.')
        self.assertEqual(len(outbox), 0)  # هیچ ایمیلی نباید ارسال شود

    def test_password_reset_request_no_authentication_required(self):
        """تست عدم نیاز به احراز هویت برای درخواست بازنشانی"""
        self.client.force_authenticate(user=None)  # بدون احراز هویت
        data = {'email': 'test@example.com'}
        response = self.client.post(self.request_url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['detail'], 'Password reset email has been sent.')
        time.sleep(10)
        self.assertEqual(len(outbox), 1)

    def test_password_reset_confirm_success(self):
        """تست بازنشانی رمز عبور با توکن و uid معتبر"""
        data = {
            'password': 'newpassword123',
            'password_confirm': 'newpassword123'
        }
        response = self.client.post(self.confirm_url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['detail'], 'Password has been reset successfully.')

        # بررسی اینکه رمز عبور جدید به درستی تنظیم شده است
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('newpassword123'))

    def test_password_reset_confirm_invalid_token(self):
        """تست خطا در صورت توکن نامعتبر"""
        invalid_url = reverse('password-reset-confirm', kwargs={'uidb64': self.uidb64, 'token': 'invalid-token'})
        data = {
            'password': 'newpassword123',
            'password_confirm': 'newpassword123'
        }
        response = self.client.post(invalid_url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['detail'], 'Invalid or expired token.')

    def test_password_reset_confirm_mismatch_password(self):
        """تست خطا در صورت عدم تطابق رمز عبور و تأیید آن"""
        data = {
            'password': 'newpassword123',
            'password_confirm': 'differentpassword123'
        }
        response = self.client.post(self.confirm_url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('password_confirm', response.data)
        self.assertEqual(response.data['password_confirm'][0], 'Passwords do not match.')

    def test_password_reset_confirm_invalid_uid(self):
        """تست خطا در صورت uid نامعتبر"""
        invalid_url = reverse('password-reset-confirm', kwargs={'uidb64': 'invalid-uid', 'token': self.token})
        data = {
            'password': 'newpassword123',
            'password_confirm': 'newpassword123'
        }
        response = self.client.post(invalid_url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data['detail'], 'Invalid user.')