# games/serializers.py
from rest_framework import serializers
from games.models import Game
import json
import ast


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
            'image_url'
        ]
        read_only_fields = ['game_id']

    def validate_name(self, value):
        # فقط برای ایجاد بازی جدید، یکتایی نام را چک کن
        if not self.instance and Game.objects.filter(name=value).exists():
            raise serializers.ValidationError(f"بازی با نام '{value}' قبلاً وجود دارد.")
        return value

    def validate_mechanics(self, value):
        # اگر mechanics به صورت لیست است، مستقیماً برگردون
        if isinstance(value, list):
            return value
        # اگر رشته است، به لیست تبدیل کن
        if isinstance(value, str):
            try:
                parsed_value = json.loads(value)
                if not isinstance(parsed_value, list):
                    raise serializers.ValidationError("فیلد mechanics باید یک لیست باشد.")
                return parsed_value
            except json.JSONDecodeError:
                try:
                    parsed_value = ast.literal_eval(value)
                    if not isinstance(parsed_value, list):
                        raise serializers.ValidationError("فیلد mechanics باید یک لیست باشد.")
                    return parsed_value
                except (ValueError, SyntaxError):
                    raise serializers.ValidationError("فیلد mechanics باید یک JSON یا لیست معتبر باشد.")
        raise serializers.ValidationError("فیلد mechanics باید یک لیست یا JSON معتبر باشد.")

    def validate_domains(self, value):
        # اگر domains به صورت لیست است، مستقیماً برگردون
        if isinstance(value, list):
            return value
        # اگر رشته است، به لیست تبدیل کن
        if isinstance(value, str):
            try:
                parsed_value = json.loads(value)
                if not isinstance(parsed_value, list):
                    raise serializers.ValidationError("فیلد domains باید یک لیست باشد.")
                return parsed_value
            except json.JSONDecodeError:
                try:
                    parsed_value = ast.literal_eval(value)
                    if not isinstance(parsed_value, list):
                        raise serializers.ValidationError("فیلد domains باید یک لیست باشد.")
                    return parsed_value
                except (ValueError, SyntaxError):
                    raise serializers.ValidationError("فیلد domains باید یک JSON یا لیست معتبر باشد.")
        raise serializers.ValidationError("فیلد domains باید یک لیست یا JSON معتبر باشد.")