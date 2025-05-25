from django.urls import reverse
from rest_framework.test import APIClient, APITestCase
from rest_framework import status
from games.models import Game
from cafe.models import Cafe, CafeGame
from users.models import User


class CafeGameDeleteAPITestCase(APITestCase):
    def setUp(self):
        self.cafe = Cafe.objects.create(name="Test Cafe", address="Some address", hourly_rate=10000)
        self.user = User.objects.create_user(
            username="owner",
            password="pass1234",
            cafe=self.cafe,
            role=User.Role.CAFE_OWNER,
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.game = Game.objects.create(
            name="Test Game",
            year_published="2020",
            min_players=2,
            max_players=4,
            play_time_minutes=60,
            min_age=8,
            users_rated=100,
            rating_average=4.5,
            bgg_rank=1,
            complexity_average="medium",
            owned_users=50,
            mechanics=["Strategy", "Card Game"],
            domains=["Family Games", "Strategy Games"],
            description="Test Description"
        )

        self.cafe_game = CafeGame.objects.create(cafe=self.cafe, game=self.game, count=5)
        self.url = reverse('cafe-games-detail', kwargs={'pk': self.cafe_game.cafe_game_id})

    def test_delete_cafe_game_success(self):
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(CafeGame.objects.filter(pk=self.cafe_game.pk).exists())

    def test_delete_cafe_game_unauthenticated(self):
        self.client.force_authenticate(user=None)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_delete_nonexistent_cafe_game(self):
        non_existent_id = 9999  # assuming this ID does not exist in the test DB
        url = reverse('cafe-games-detail', kwargs={'pk': non_existent_id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

