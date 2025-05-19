from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from users.models import User
from cafe.models import Cafe


class AuthenticationTestCase(TestCase):
    def setUp(self):
        # Create test cafe
        self.cafe = Cafe.objects.create(
            name="Test Cafe",
            address="123 Test St",
            hourly_rate=20000
        )

        # Create test users with different roles
        self.admin_user = User.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="adminpass123",
            role=User.Role.ADMIN
        )

        self.cafe_owner = User.objects.create_user(
            username="owner",
            email="owner@example.com",
            password="ownerpass123",
            cafe=self.cafe,
            role=User.Role.CAFE_OWNER
        )

        self.employee = User.objects.create_user(
            username="employee",
            email="employee@example.com",
            password="employeepass123",
            cafe=self.cafe,
            role=User.Role.EMPLOYEE
        )

        # Setup API client
        self.client = APIClient()

    def test_successful_login(self):
        """Test successful login for different user roles"""
        test_cases = [
            (self.admin_user, "adminpass123"),
            (self.cafe_owner, "ownerpass123"),
            (self.employee, "employeepass123")
        ]

        for user, password in test_cases:
            url = reverse('token_obtain_pair')
            response = self.client.post(url, {
                'username': user.username,
                'password': password
            })

            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.assertIn('access', response.data)
            self.assertIn('refresh', response.data)

    def test_failed_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        url = reverse('token_obtain_pair')
        response = self.client.post(url, {
            'username': 'admin',
            'password': 'wrongpassword'
        })

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertNotIn('access', response.data)
        self.assertNotIn('refresh', response.data)

    def test_failed_login_missing_credentials(self):
        """Test login with missing credentials"""
        url = reverse('token_obtain_pair')
        response = self.client.post(url, {})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_token_refresh(self):
        """Test token refresh functionality"""
        # First login to get tokens
        login_url = reverse('token_obtain_pair')
        login_response = self.client.post(login_url, {
            'username': 'admin',
            'password': 'adminpass123'
        })

        refresh_token = login_response.data['refresh']
        
        # Try to refresh the token
        refresh_url = reverse('token_refresh')
        refresh_response = self.client.post(refresh_url, {
            'refresh': refresh_token
        })

        self.assertEqual(refresh_response.status_code, status.HTTP_200_OK)
        self.assertIn('access', refresh_response.data)

    def test_protected_endpoint_access(self):
        """Test access to protected endpoints with valid token"""
        # Login to get token
        login_url = reverse('token_obtain_pair')
        login_response = self.client.post(login_url, {
            'username': 'admin',
            'password': 'adminpass123'
        })

        access_token = login_response.data['access']
        
        # Test accessing a protected endpoint
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        profile_url = reverse('user-profile')
        response = self.client.get(profile_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_protected_endpoint_no_token(self):
        """Test access to protected endpoints without token"""
        profile_url = reverse('user-profile')
        response = self.client.get(profile_url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_protected_endpoint_invalid_token(self):
        """Test access to protected endpoints with invalid token"""
        self.client.credentials(HTTP_AUTHORIZATION='Bearer invalid_token')
        profile_url = reverse('user-profile')
        response = self.client.get(profile_url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED) 