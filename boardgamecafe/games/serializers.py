from rest_framework import serializers
from games.models import Game


class GameSerializer(serializers.ModelSerializer):
    class Meta:
        model = Game
        fields = [
            'game_id',
            'name',
            'year_published',
            'min_players',
            'max_players',
            'play_time_minutes',
            'min_age',
            'users_rated',
            'rating_average',
            'bgg_rank',
            'complexity_average',
            'owned_users',
            'mechanics',
            'domains',
            'description'
        ]
        read_only_fields = ['game_id']

    def validate_name(self, value):
        # بررسی یکتا بودن نام بازی
        if Game.objects.filter(name=value).exists():
            raise serializers.ValidationError(f"بازی با نام '{value}' قبلاً وجود دارد.")
        return value
