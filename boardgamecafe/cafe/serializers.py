# cafe/serializers.py
from rest_framework import serializers
from .models import User, Cafe


class CafeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cafe
        fields = '__all__'


class UserSerializer(serializers.ModelSerializer):
    cafe = CafeSerializer()

    class Meta:
        model = User
        fields = '__all__'
