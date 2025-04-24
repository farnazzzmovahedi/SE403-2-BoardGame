# cafe/serializers.py
from rest_framework import serializers
from cafe.models import Cafe


class CafeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cafe
        fields = ['cafe_id', 'name', 'address']


