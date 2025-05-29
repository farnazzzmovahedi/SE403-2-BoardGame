from rest_framework import serializers
from .models import Session


class InvoiceCreateSerializer(serializers.Serializer):
    session_id = serializers.IntegerField()
    discount_percent = serializers.FloatField(required=False, default=0)

    def validate_session_id(self, value):
        if not Session.objects.filter(session_id=value).exists():
            raise serializers.ValidationError("Invalid session_id. Session does not exist.")
        return value

    def validate_discount_percent(self, value):
        if value < 0 or value > 100:
            raise serializers.ValidationError("Discount percent must be between 0 and 100.")
        return value
