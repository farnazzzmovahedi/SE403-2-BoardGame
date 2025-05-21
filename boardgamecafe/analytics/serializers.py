# analytics/serializers.py
from rest_framework import serializers
from django.utils import timezone
from .models import GameUsage
from cafe.models import Cafe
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
            'created_at'
        ]
        read_only_fields = ['game_usage_id', 'created_at']

    def validate(self, data):
        try:
            cafe = Cafe.objects.get(id=data['cafe_id'])
        except Cafe.DoesNotExist:
            raise serializers.ValidationError({"cafe_id": "Cafe not found"})

        try:
            game = Game.objects.get(id=data['game_id'])
        except Game.DoesNotExist:
            raise serializers.ValidationError({"game_id": "Game not found"})

        data['cafe'] = cafe
        data['game'] = game
        return data

    def create(self, validated_data):
        return GameUsage.objects.create(
            cafe=validated_data['cafe'],
            game=validated_data['game'],
            usage_date=validated_data.get('usage_date', timezone.now()),
            created_at=timezone.now()
        )
