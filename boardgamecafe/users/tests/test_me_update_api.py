from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.contrib.auth import get_user_model

User = get_user_model()

class UserProfileViewTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client = APIClient()
        self.url = reverse('user-profile')  # Replace with your actual URL name

    def test_put_user_profile_authenticated_partial_update(self):
        self.client.force_authenticate(user=self.user)

        data = {
            'email': 'newemail@example.com',  # example of partial update
        }

        response = self.client.put(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], data['email'])

        # Refresh user from db and check updated value
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, data['email'])

    def test_put_user_profile_unauthenticated(self):
        data = {
            'email': 'newemail@example.com',
        }
        response = self.client.put(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
