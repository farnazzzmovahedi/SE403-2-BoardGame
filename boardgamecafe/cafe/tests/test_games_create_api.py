from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from games.models import Game
from users.models import User
from cafe.models import Cafe
import json

class CafeGameCreateAPITestCase(TestCase):
    def setUp(self):
        self.cafe = Cafe.objects.create(
            name="Test Cafe",
            address="Some address",
            hourly_rate=10000
        )
        self.user = User.objects.create_user(
            username="owner",
            password="pass1234",
            cafe=self.cafe,
            role=User.Role.CAFE_OWNER,
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        # Existing game to test linking scenario
        self.existing_game = Game.objects.create(
            name="Codenames",
            year_published="2019",
            min_players=2,
            max_players=4,
            play_time_minutes=45,
            min_age=10,
            users_rated=50,
            rating_average=4.2,
            bgg_rank=5,
            complexity_average="medium",
            owned_users=30,
            mechanics=["Strategy"],
            domains=["Family Games"],
            description="An existing test game"
        )

        self.url = reverse('cafe-games-list')

    def test_create_cafe_game_with_existing_game(self):
        """Test adding a game by referencing existing game name"""
        data = {
            "cafe": self.cafe.pk,
            "game": {
                "name": self.existing_game.name  # Just the name of existing game
            },
            "count": 3,
        }
        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['game'], self.existing_game.name)

    def test_create_cafe_game_with_new_game(self):
        """Test adding a new game by providing full game data"""
        new_game_data = {
            "name": "Brand New Game",
            "year_published": "2023",
            "min_players": 1,
            "max_players": 5,
            "play_time_minutes": 30,
            "min_age": 12,
            "users_rated": 0,
            "rating_average": 0.0,
            "bgg_rank": 0,
            "complexity_average": "easy",
            "owned_users": 0,
            "mechanics": ["Cooperative"],
            "domains": ["Adventure Games"],
            "description": "A brand new test game"
        }

        data = {
            "cafe": self.cafe.pk,
            "game": new_game_data,
            "count": 1,
        }
        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['game'], new_game_data['name'])

    def test_create_cafe_game_invalid_missing_name(self):
        """Test validation error when 'name' missing in game dict"""
        data = {
            "cafe": self.cafe.pk,
            "game": {
                # Missing 'name' field here
                "year_published": "2023"
            },
            "count": 1,
        }
        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('game', response.data)
        self.assertIn('name', response.data['game'])

    def test_create_cafe_game_invalid_count_negative(self):
        """Test validation error when count is negative"""
        data = {
            "cafe": self.cafe.pk,
            "game": {
                "name": "Some Game"
            },
            "count": -5,
        }
        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)

    def test_create_cafe_game_unauthenticated(self):
        """Test that unauthenticated users cannot add games"""
        self.client.force_authenticate(user=None)
        data = {
            "cafe": self.cafe.pk,
            "game": {
                "name": self.existing_game.name
            },
            "count": 1,
        }
        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
