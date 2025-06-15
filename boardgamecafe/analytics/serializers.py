# analytics/serializers.py
from django.utils import timezone
from rest_framework import serializers

from .models import GameUsage
from cafe.models import Cafe, CafeGame
from games.models import Game


class GameUsageSerializer(serializers.ModelSerializer):
    cafe_id = serializers.IntegerField(write_only=True)
    game_id = serializers.IntegerField(write_only=True)
    cafe_name = serializers.CharField(source='cafe.name', read_only=True)
    game_name = serializers.CharField(source='game.name', read_only=True)

    class Meta:
        model = GameUsage
        fields = [
            'game_usage_id',
            'cafe_id',
            'game_id',
            'cafe_name',
            'game_name',
            'usage_date',
        ]
        read_only_fields = ['game_usage_id']

    def validate(self, data):
        try:
            cafe = Cafe.objects.get(cafe_id=data['cafe_id'])
        except Cafe.DoesNotExist:
            raise serializers.ValidationError({"cafe_id": "Cafe not found"})

        try:
            cafe_game = CafeGame.objects.get(cafe_game_id=data['game_id'])
        except CafeGame.DoesNotExist:
            raise serializers.ValidationError({"game_id": "CafeGame not found"})

        game = cafe_game.game

        data['cafe'] = cafe
        data['game'] = game
        return data

    def create(self, validated_data):
        return GameUsage.objects.create(
            cafe=validated_data['cafe'],
            game=validated_data['game'],
            usage_date=validated_data.get('usage_date', timezone.now()),
        )


class GameUsageCountSerializer(serializers.Serializer):
    cafe_game_id = serializers.IntegerField()
    game_name = serializers.CharField()
    cafe_name = serializers.CharField()
    usage_count = serializers.IntegerField()
    image_url = serializers.URLField()