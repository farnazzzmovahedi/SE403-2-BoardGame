# billings/serializers.py
from rest_framework import serializers
from .models import Session


class InvoiceCreateSerializer(serializers.Serializer):
    session_id = serializers.IntegerField()
    discount_percent = serializers.FloatField(default=0, required=False)

    def validate_session_id(self, value):
        if not Session.objects.filter(session_id=value).exists():
            raise serializers.ValidationError("Invalid session_id. Session does not exist.")
        return value

    def validate_discount_percent(self, value):
        if not (0 <= value <= 100):
            raise serializers.ValidationError("Discount percent must be between 0 and 100.")
        return value
