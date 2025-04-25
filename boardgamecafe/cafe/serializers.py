# cafe/serializers.py
from rest_framework import serializers
from .models import CafeGame, Cafe
from games.models import Game


class CafeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cafe
        fields = ['cafe_id', 'name', 'address']


class CafeGameSerializer(serializers.ModelSerializer):
    cafe = serializers.PrimaryKeyRelatedField(queryset=Cafe.objects.all())
    game = serializers.CharField(source='game.name')  # دریافت نام بازی به جای game_id
    in_use = serializers.IntegerField(required=False)  # in_use اختیاری است

    class Meta:
        model = CafeGame
        fields = ['cafe_game_id', 'cafe', 'game', 'count', 'in_use']
        read_only_fields = ['cafe_game_id']

    def validate(self, data):
        # استخراج cafe و game از داده‌ها
        cafe = data.get('cafe')
        game_name = data.get('game', {}).get('name')  # نام بازی را از داده‌ها می‌خوانیم

        # پیدا کردن شیء Game بر اساس نام
        try:
            game = Game.objects.get(name=game_name)
        except Game.DoesNotExist:
            raise serializers.ValidationError(f"بازی با نام '{game_name}' یافت نشد.")

        # جایگزینی نام بازی با شیء Game در داده‌ها
        data['game'] = game

        # بررسی اینکه آیا این بازی قبلاً به کافه اضافه شده است
        if CafeGame.objects.filter(cafe=cafe, game=game).exists():
            raise serializers.ValidationError("این بازی قبلاً به این کافه اضافه شده است.")

        # اعتبارسنجی count و in_use
        count = data.get('count', 1)  # مقدار پیش‌فرض count در مدل 1 است
        in_use = data.get('in_use', 0)  # مقدار پیش‌فرض in_use در مدل 0 است

        if count < 0:
            raise serializers.ValidationError("تعداد کل (count) نمی‌تواند منفی باشد.")
        if in_use < 0:
            raise serializers.ValidationError("تعداد در حال استفاده (in_use) نمی‌تواند منفی باشد.")
        if in_use > count:
            raise serializers.ValidationError("تعداد در حال استفاده (in_use) نمی‌تواند بیشتر از تعداد کل (count) باشد.")

        return data

    def create(self, validated_data):
        # اطمینان از اینکه in_use هنگام ایجاد 0 باشد
        validated_data['in_use'] = 0
        return CafeGame.objects.create(**validated_data)

    def to_representation(self, instance):
        # هنگام نمایش، نام بازی را به جای شیء Game برگردانیم
        representation = super().to_representation(instance)
        representation['game'] = instance.game.name
        return representation