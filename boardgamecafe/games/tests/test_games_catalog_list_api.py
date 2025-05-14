from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from games.models import Game
from users.models import User
from cafe.models import Cafe


class GamesListAPITestCase(TestCase):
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

        # Create test games
        self.game1 = Game.objects.create(
            name="Test Game 1",
            description="Test Description 1",
            min_players=2,
            max_players=4,
            play_time_minutes=60,
            year_published="2020",
            min_age=8,
            users_rated=100,
            rating_average=4.5,
            bgg_rank=1,
            complexity_average="medium",
            owned_users=50,
            mechanics=["Strategy", "Card Game"],
            domains=["Family Games", "Strategy Games"]
        )

        self.game2 = Game.objects.create(
            name="Test Game 2",
            description="Test Description 2",
            min_players=3,
            max_players=6,
            play_time_minutes=90,
            year_published="2021",
            min_age=10,
            users_rated=200,
            rating_average=4.8,
            bgg_rank=2,
            complexity_average="hard",
            owned_users=75,
            mechanics=["Strategy", "Dice"],
            domains=["Strategy Games", "Thematic Games"]
        )

        # Setup API client
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_list_games_without_search(self):
        """Test retrieving list of games without search query"""
        url = reverse('games-catalog-list')
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)  # Should return empty list as per implementation

    def test_list_games_with_search(self):
        """Test retrieving list of games with search query"""
        url = reverse('games-catalog-list')
        response = self.client.get(url, {'search': 'Test Game'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        
        # Verify game details
        game_names = [game['name'] for game in response.data]
        self.assertIn(self.game1.name, game_names)
        self.assertIn(self.game2.name, game_names)

    def test_list_games_with_partial_search(self):
        """Test retrieving list of games with partial search query"""
        url = reverse('games-catalog-list')
        response = self.client.get(url, {'search': 'Game 1'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], self.game1.name)

    def test_list_games_with_no_matches(self):
        """Test retrieving list of games with search query that has no matches"""
        url = reverse('games-catalog-list')
        response = self.client.get(url, {'search': 'Nonexistent Game'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_list_games_unauthorized(self):
        """Test retrieving games without authentication"""
        self.client.force_authenticate(user=None)
        url = reverse('games-catalog-list')
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_game_details_in_response(self):
        """Test that game details are correctly included in the response"""
        url = reverse('games-catalog-list')
        response = self.client.get(url, {'search': 'Test Game'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        game = response.data[0]

        # Check all required fields are present
        required_fields = [
            'game_id', 'name', 'year_published', 'min_players', 'max_players',
            'play_time_minutes', 'min_age', 'users_rated', 'rating_average',
            'bgg_rank', 'complexity_average', 'owned_users', 'mechanics',
            'domains', 'description'
        ]
        for field in required_fields:
            self.assertIn(field, game)

        # Verify some specific values
        self.assertEqual(game['min_players'], 2)
        self.assertEqual(game['max_players'], 4)
        self.assertEqual(game['play_time_minutes'], 60)
        self.assertEqual(len(game['mechanics']), 2)
        self.assertEqual(len(game['domains']), 2) 