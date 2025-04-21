# cafe/serializers.py
from rest_framework import serializers
from .models import User, Cafe, Game


class CafeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cafe
        fields = ['cafe_id', 'name', 'address']


class UserSerializer(serializers.ModelSerializer):
    cafe = CafeSerializer()
    role = serializers.CharField(source='get_role_display', read_only=True)  # اضافه کردن برچسب فارسی

    class Meta:
        model = User
        fields = ['user_id', 'cafe', 'email', 'username', 'role', 'first_name', 'last_name']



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
            'description',
            'created_at'
        ]