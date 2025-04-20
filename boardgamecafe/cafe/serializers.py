from rest_framework import serializers
from .models import Game

class GameSerializer(serializers.ModelSerializer):
    class Meta:
        model = Game
        fields = [
            'game_id',
            'name',
            'year_published',
            'min_players',
            'max_players',
            'play_time',
            'min_age',
            'users_rated',
            'rating_average',
            'bgg_rank',
            'complexity_average',
            'owned_users',
            'mechanics',
            'domains',
            'description',
            'created_at'
        ]