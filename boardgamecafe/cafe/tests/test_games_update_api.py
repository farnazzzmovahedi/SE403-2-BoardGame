from django.urls import reverse
from rest_framework.test import APIClient, APITestCase
from rest_framework import status
from games.models import Game
from cafe.models import Cafe, CafeGame
from users.models import User


class CafeGameUpdateAPITestCase(APITestCase):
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

    def test_update_cafe_game_success(self):
        data = {
            "count": 10
        }
        response = self.client.put(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], "بازی با موفقیت ویرایش شد")

        self.cafe_game.refresh_from_db()
        self.assertEqual(self.cafe_game.count, 10)
        self.assertEqual(self.cafe_game.in_use, 0)

    def test_update_cafe_game_invalid_data(self):
        data = {
            "count": -5
        }
        response = self.client.put(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('count', response.data)

    def test_update_cafe_game_invalid_in_use_greater_than_count(self):
        data = {
            "count": 3,
            "in_use": 5  # invalid: in_use > count
        }
        response = self.client.put(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)
        self.assertIn('in_use', str(response.data['non_field_errors'][0]))

    def test_update_cafe_game_valid_in_use(self):
        data = {
            "in_use": 4
        }
        response = self.client.put(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], "بازی با موفقیت ویرایش شد")

        self.cafe_game.refresh_from_db()
        self.assertEqual(self.cafe_game.in_use, 4)

    def test_update_cafe_game_unauthenticated(self):
        self.client.force_authenticate(user=None)
        data = {"count": 10}
        response = self.client.put(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
