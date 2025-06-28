from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.contrib.auth import get_user_model

User = get_user_model()

class UserProfileViewTests(APITestCase):
    def setUp(self):
        # Create a test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client = APIClient()
        self.url = reverse('user-profile')  # Replace 'user-profile' with your URL name

    def test_get_user_profile_authenticated(self):
        # Authenticate as the test user
        self.client.force_authenticate(user=self.user)

        # Call the GET endpoint
        response = self.client.get(self.url)

        # Assert the response status code is 200 OK
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Assert the returned data contains the expected username and email
        self.assertEqual(response.data['username'], self.user.username)
        self.assertEqual(response.data['email'], self.user.email)

    def test_get_user_profile_unauthenticated(self):
        # Call the GET endpoint without authentication
        response = self.client.get(self.url)

        # Assert that unauthorized users cannot access the profile
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
