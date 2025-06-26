# cafe/serializers.py
import ast
import json
import os

from openai import OpenAI

from games.serializers import GameSerializer  # وارد کردن GameSerializer
from rest_framework import serializers

from games.utils import upload_file_to_s3, generate_file_url, update_game_image_url
from reservations.models import Session, SessionCustomer, SessionGame
from .models import CafeGame, Cafe, Table, TableStatus
from games.models import Game

from django.conf import settings


class CafeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cafe
        fields = ['cafe_id', 'name', 'address', 'hourly_rate']


class CafeGameSerializer(serializers.ModelSerializer):
    cafe = serializers.PrimaryKeyRelatedField(queryset=Cafe.objects.all())
    game = serializers.CharField(source='game.name')  # برای دریافت ورودی (ایجاد/ویرایش)
    game_detail = serializers.SerializerMethodField()  # برای نمایش اطلاعات کامل بازی در پاسخ
    ai_description = serializers.SerializerMethodField()  # توضیح هوش مصنوعی
    in_use = serializers.IntegerField(required=False)

    class Meta:
        model = CafeGame
        fields = ['cafe_game_id', 'cafe', 'game', 'game_detail', 'count', 'in_use', 'ai_description']
        read_only_fields = ['cafe_game_id']

    def get_game_detail(self, obj):
        return GameSerializer(obj.game).data

    def get_ai_description(self, obj):
        # Only generate if context requests it
        if self.context.get('include_ai_description'):
            # Check if description is empty or blank
            if obj.game.description and obj.game.description.strip() != "":
                # If description exists, just return it (or None)
                return None
            else:
                prompt = f"در مورد بازی {obj.game.name} در حدود ۱۰۰ کلمه بنویس."
                try:
                    client = OpenAI(
                        base_url="https://ai.liara.ir/api/v1/685d4fefd83a919cb2b0882c",
                        api_key=settings.LIARA_API_KEY,
                        default_headers={
                            "x-teamid": "685a63c1455b1dc4714a3197"
                        }
                    )

                    completion = client.chat.completions.create(
                        model="openai/gpt-4o-mini",
                        messages=[
                            {"role": "system", "content": "شما یک فرد علاقه‌مند به بازی‌های رومیزی هستید"},
                            {"role": "user", "content": prompt},
                        ],
                    )
                    return completion.choices[0].message.content
                except Exception as e:
                    return e.__str__()
                    # return "توضیحی یافت نشد."
        return None

    def validate(self, data):
        cafe = data.get('cafe')
        game_name = data.get('game', {}).get('name')

        try:
            game = Game.objects.get(name=game_name)
        except Game.DoesNotExist:
            raise serializers.ValidationError(f"بازی با نام '{game_name}' یافت نشد.")

        data['game'] = game

        if self.instance is None and CafeGame.objects.filter(cafe=cafe, game=game).exists():
            raise serializers.ValidationError("این بازی قبلاً به این کافه اضافه شده است.")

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
        representation = super().to_representation(instance)
        representation['game'] = instance.game.name
        return representation


class AddNewGameToCafeSerializer(serializers.Serializer):
    cafe = serializers.PrimaryKeyRelatedField(queryset=Cafe.objects.all())
    game = serializers.DictField()  # به جای GameSerializer، از DictField استفاده می‌کنیم
    count = serializers.IntegerField(default=1)

    def validate(self, data):
        # اعتبارسنجی count
        count = data.get('count', 1)
        if count < 0:
            raise serializers.ValidationError("تعداد کل (count) نمی‌تواند منفی باشد.")

        # استخراج داده‌های بازی
        game_data = data['game']
        game_name = game_data.get('name')

        if not game_name:
            raise serializers.ValidationError({"game": {"name": "نام بازی الزامی است."}})

        # چک کردن وجود بازی در جدول Game
        try:
            existing_game = Game.objects.get(name=game_name)
            # اگر بازی وجود داره، شیء بازی رو ذخیره کن
            data['game_instance'] = existing_game
        except Game.DoesNotExist:
            # اگر بازی وجود نداره، داده‌های جدید رو اعتبارسنجی کن
            # پردازش دستی mechanics و domains
            if 'mechanics' in game_data and isinstance(game_data['mechanics'], str):
                try:
                    game_data['mechanics'] = json.loads(game_data['mechanics'])
                except json.JSONDecodeError:
                    try:
                        game_data['mechanics'] = ast.literal_eval(game_data['mechanics'])
                    except (ValueError, SyntaxError):
                        raise serializers.ValidationError({"game": {"mechanics": "فیلد mechanics باید یک JSON یا لیست معتبر باشد."}})
                if not isinstance(game_data['mechanics'], list):
                    raise serializers.ValidationError({"game": {"mechanics": "فیلد mechanics باید یک لیست باشد."}})

            if 'domains' in game_data and isinstance(game_data['domains'], str):
                try:
                    game_data['domains'] = json.loads(game_data['domains'])
                except json.JSONDecodeError:
                    try:
                        game_data['domains'] = ast.literal_eval(game_data['domains'])
                    except (ValueError, SyntaxError):
                        raise serializers.ValidationError({"game": {"domains": "فیلد domains باید یک JSON یا لیست معتبر باشد."}})
                if not isinstance(game_data['domains'], list):
                    raise serializers.ValidationError({"game": {"domains": "فیلد domains باید یک لیست باشد."}})

            game_serializer = GameSerializer(data=game_data)
            game_serializer.is_valid(raise_exception=True)
            data['game_data'] = game_data  # نگه داشتن داده برای ایجاد

        return data

    def create(self, validated_data):
        cafe = validated_data['cafe']
        count = validated_data['count']

        # اگر بازی موجوده
        if 'game_instance' in validated_data:
            game = validated_data['game_instance']
        else:
            image_file = validated_data['game'].get('image_file')
            game_name = validated_data['game'].get('name')

            # ایجاد بازی جدید
            game_serializer = GameSerializer(data=validated_data['game_data'])
            game_serializer.is_valid(raise_exception=True)
            game = game_serializer.save()

            if image_file:
                object_key = f"images/{game_name}.jpg"
                upload_file_to_s3(file_path=image_file, object_key=object_key)
                public_url = generate_file_url(object_key=object_key)
                update_game_image_url(game_name=game_name, image_url=public_url)

        # چک کردن اینکه بازی قبلاً به کافه اضافه نشده
        if CafeGame.objects.filter(cafe=cafe, game=game).exists():
            raise serializers.ValidationError(
                {"error": "این بازی قبلاً به این کافه اضافه شده است."}
            )

        # ایجاد رکورد در CafeGame
        cafe_game = CafeGame.objects.create(
            cafe=cafe,
            game=game,
            count=count,
            in_use=0
        )
        return cafe_game

    def to_representation(self, instance):
        # استفاده از CafeGameSerializer برای نمایش پاسخ
        return CafeGameSerializer(instance).data


class CafeGameEditSerializer(serializers.ModelSerializer):
    class Meta:
        model = CafeGame
        fields = ['count', 'in_use']
        extra_kwargs = {
            'count': {'required': True, 'min_value': 0},
            'in_use': {'required': False, 'min_value': 0},
        }

    def validate(self, data):
        count = data.get('count', self.instance.count)
        in_use = data.get('in_use', self.instance.in_use)

        if in_use > count:
            raise serializers.ValidationError("تعداد بازی های در حال استفاده (in_use) نمی‌تواند بیشتر از تعداد کل (count) باشد.")

        return data


class TableSerializer(serializers.ModelSerializer):
    status = serializers.SlugRelatedField(
        slug_field='name',
        queryset=TableStatus.objects.all(),
        default=serializers.CreateOnlyDefault(lambda: TableStatus.objects.get(name='در دسترس'))
    )

    class Meta:
        model = Table
        fields = ['table_id', 'table_number', 'capacity', 'status']
        read_only_fields = ['table_id']


class TableSessionSerializer(serializers.ModelSerializer):
    customers_num = serializers.SerializerMethodField()
    games = serializers.SerializerMethodField()
    start_time = serializers.SerializerMethodField()

    class Meta:
        model = Session
        fields = ['session_id', 'customers_num', 'games', 'start_time']  # Added session_id

    def get_customers_num(self, obj):
        return SessionCustomer.objects.filter(
            session=obj,
            leave_time__isnull=True
        ).count()

    def get_games(self, obj):
        return [
            {
                'cafe_game_id': sg.cafe_game.cafe_game_id,
                'name': sg.cafe_game.game.name
            }
            for sg in SessionGame.objects.filter(session=obj)
        ]

    def get_start_time(self, obj):
        return obj.start_time.strftime('%H:%M') if obj.start_time else None
