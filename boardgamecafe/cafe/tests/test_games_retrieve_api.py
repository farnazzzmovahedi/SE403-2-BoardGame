from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status

from cafe.models import Cafe, CafeGame
from games.models import Game
from users.models import User


class CafeGameRetrieveAPITestCase(TestCase):
    def setUp(self):
        # Create test cafe
        self.cafe = Cafe.objects.create(
            name="Test Cafe",
            address="123 Test St",
            hourly_rate=20000
        )

        # Create test user
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpass123",
            cafe=self.cafe,
            role=User.Role.CAFE_OWNER
        )

        # Create a game and cafe game
        self.game = Game.objects.create(
            name="Sample Game",
            description="A fun game",
            min_players=2,
            max_players=4,
            play_time_minutes=45,
            year_published="2019",
            min_age=10,
            users_rated=120,
            rating_average=4.2,
            bgg_rank=50,
            complexity_average="medium",
            owned_users=30,
            mechanics=["Strategy"],
            domains=["Family Games"]
        )

        self.cafe_game = CafeGame.objects.create(
            cafe=self.cafe,
            game=self.game,
            count=3,
            in_use=1
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_retrieve_cafe_game_success(self):
        """Test retrieving a cafe game successfully"""
        url = reverse('cafe-games-detail', kwargs={'pk': self.cafe_game.cafe_game_id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['cafe_game_id'], self.cafe_game.cafe_game_id)
        self.assertIn('game', response.data)
        self.assertEqual(response.data['count'], 3)

    def test_retrieve_cafe_game_forbidden_without_cafe(self):
        """Test retrieving a cafe game fails if user has no cafe"""
        self.user.cafe = None
        self.user.save()

        url = reverse('cafe-games-detail', kwargs={'pk': self.cafe_game.cafe_game_id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(response.data['error'], "کاربر به هیچ کافه‌ای مرتبط نیست")

    def test_retrieve_cafe_game_not_found(self):
        """Test retrieving a non-existent cafe game returns 404"""
        url = reverse('cafe-games-detail', kwargs={'pk': 99999})  # unlikely to exist
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_retrieve_cafe_game_unauthenticated(self):
        """Test retrieving a cafe game without authentication fails"""
        self.client.force_authenticate(user=None)
        url = reverse('cafe-games-detail', kwargs={'pk': self.cafe_game.cafe_game_id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
