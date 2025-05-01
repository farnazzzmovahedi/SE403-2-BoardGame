# cafe/serializers.py
from games.serializers import GameSerializer  # وارد کردن GameSerializer
from rest_framework import serializers
from .models import CafeGame, Cafe, Table
from games.models import Game


class CafeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cafe
        fields = ['cafe_id', 'name', 'address']


class CafeGameSerializer(serializers.ModelSerializer):
    cafe = serializers.PrimaryKeyRelatedField(queryset=Cafe.objects.all())
    game = serializers.CharField(source='game.name')  # برای دریافت ورودی (ایجاد/ویرایش)
    game_detail = serializers.SerializerMethodField()  # برای نمایش اطلاعات کامل بازی در پاسخ
    in_use = serializers.IntegerField(required=False)

    class Meta:
        model = CafeGame
        fields = ['cafe_game_id', 'cafe', 'game', 'game_detail', 'count', 'in_use']
        read_only_fields = ['cafe_game_id']

    def get_game_detail(self, obj):
        # استفاده از GameSerializer برای نمایش اطلاعات کامل بازی
        return GameSerializer(obj.game).data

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

        # بررسی اینکه آیا این بازی قبلاً به این کافه اضافه شده است (فقط برای ایجاد)
        if self.instance is None and CafeGame.objects.filter(cafe=cafe, game=game).exists():
            raise serializers.ValidationError("این بازی قبلاً به این کافه اضافه شده است.")

        # اعتبارسنجی count و in_use
        count = data.get('count', 1)
        in_use = data.get('in_use', 0)

        if count < 0:
            raise serializers.ValidationError("تعداد کل (count) نمی‌تواند منفی باشد.")
        if in_use < 0:
            raise serializers.ValidationError("تعداد در حال استفاده (in_use) نمی‌تواند منفی باشد.")
        if in_use > count:
            raise serializers.ValidationError("تعداد در حال استفاده (in_use) نمی‌تواند بیشتر از تعداد کل (count) باشد.")

        return data

    def create(self, validated_data):
        validated_data['in_use'] = 0
        return CafeGame.objects.create(**validated_data)

    def to_representation(self, instance):
        # هنگام نمایش، نام بازی را به جای شیء Game برگردانیم (برای فیلد game)
        representation = super().to_representation(instance)
        representation['game'] = instance.game.name
        return representation


class AddNewGameToCafeSerializer(serializers.Serializer):
    cafe = serializers.PrimaryKeyRelatedField(queryset=Cafe.objects.all())
    game = GameSerializer()  # برای دریافت اطلاعات بازی جدید
    count = serializers.IntegerField(default=1)

    def validate(self, data):
        # اعتبارسنجی count
        count = data.get('count', 1)
        if count < 0:
            raise serializers.ValidationError("تعداد کل (count) نمی‌تواند منفی باشد.")
        return data

    def create(self, validated_data):
        # استخراج داده‌ها
        cafe = validated_data['cafe']
        game_data = validated_data['game']
        count = validated_data['count']

        # ایجاد بازی جدید در مدل Game
        game_serializer = GameSerializer(data=game_data)
        game_serializer.is_valid(raise_exception=True)
        game = game_serializer.save()  # بازی جدید ذخیره می‌شود

        # ایجاد رکورد در CafeGame (مشابه AddGameToCafeView)
        cafe_game = CafeGame.objects.create(
            cafe=cafe,
            game=game,
            count=count,
            in_use=0  # مقدار پیش‌فرض برای in_use
        )
        return cafe_game

    def to_representation(self, instance):
        # استفاده از CafeGameSerializer برای نمایش پاسخ
        return CafeGameSerializer(instance).data


class CafeGameEditSerializer(serializers.ModelSerializer):
    class Meta:
        model = CafeGame
        fields = ['count']
        extra_kwargs = {
            'count': {'required': True, 'min_value': 0}
        }


class TableSerializer(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = ['table_id', 'table_number', 'capacity', 'status']
        read_only_fields = ['table_id']
