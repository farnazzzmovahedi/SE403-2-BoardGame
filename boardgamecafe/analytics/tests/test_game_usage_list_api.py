from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status

from analytics.models import GameUsage
from users.models import User
from cafe.models import Cafe, CafeGame
from games.models import Game
from django.utils import timezone

class GameUsageViewSetTestCase(TestCase):
    def setUp(self):
        self.cafe = Cafe.objects.create(name="Cafe Test", address="123 Test Lane", hourly_rate=20000)

        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpass123",
            cafe=self.cafe,
            role=User.Role.CAFE_OWNER
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            email="other@example.com",
            password="otherpass123",
            role=User.Role.CAFE_OWNER
        )

        self.game1 = Game.objects.create(name="Game One", year_published="2020", min_players=2, max_players=4)
        self.game2 = Game.objects.create(name="Game Two", year_published="2021", min_players=1, max_players=2)

        self.cafe_game1 = CafeGame.objects.create(cafe=self.cafe, game=self.game1, count=3)
        self.cafe_game2 = CafeGame.objects.create(cafe=self.cafe, game=self.game2, count=2)

        # Create usage logs
        GameUsage.objects.create(cafe=self.cafe, game=self.game1, usage_date=timezone.now().date())
        GameUsage.objects.create(cafe=self.cafe, game=self.game1, usage_date=timezone.now().date())
        GameUsage.objects.create(cafe=self.cafe, game=self.game2, usage_date=timezone.now().date())

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        # Assuming the route name is: game-usage-list
        self.url = reverse("game-usage-list")

    def test_game_usage_success(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

        game_names = [item["game_name"] for item in response.data]
        self.assertIn("Game One", game_names)
        self.assertIn("Game Two", game_names)

        usage_counts = {item["game_name"]: item["usage_count"] for item in response.data}
        self.assertEqual(usage_counts["Game One"], 2)
        self.assertEqual(usage_counts["Game Two"], 1)

    def test_game_usage_unauthenticated(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_game_usage_user_without_cafe(self):
        self.client.force_authenticate(user=self.other_user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn("error", response.data)
