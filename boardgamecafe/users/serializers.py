from rest_framework import serializers

from cafe.serializers import CafeSerializer
from users.models import User


class UserSerializer(serializers.ModelSerializer):
    cafe = CafeSerializer()

    class Meta:
        model = User
        fields = ['user_id', 'cafe', 'email', 'username', 'role', 'first_name', 'last_name']
