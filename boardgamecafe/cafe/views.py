from rest_framework import viewsets, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from games.models import Game
from games.serializers import GameSerializer
from .models import Cafe, CafeGame, Table
from .serializers import CafeGameSerializer, AddNewGameToCafeSerializer, CafeGameEditSerializer, TableSerializer
from django.shortcuts import get_object_or_404


class CafeGameViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def list(self, request, cafe_id=None):
        cafe = get_object_or_404(Cafe, cafe_id=cafe_id)
        self.check_user_permission(request.user, cafe)

        cafe_games = CafeGame.objects.filter(cafe=cafe).select_related('game')
        if not cafe_games.exists():
            return Response({"error": "No games found for this cafe"}, status=status.HTTP_404_NOT_FOUND)

        serializer = CafeGameSerializer(cafe_games, many=True)
        return Response(serializer.data)

    def create(self, request, cafe_id=None):
        cafe = get_object_or_404(Cafe, cafe_id=cafe_id)
        self.check_user_permission(request.user, cafe)

        # استفاده از AddNewGameToCafeSerializer برای گرفتن اطلاعات بازی
        serializer = AddNewGameToCafeSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        # استخراج داده‌ها
        game_data = serializer.validated_data['game']
        count = serializer.validated_data['count']

        # سرچ نام بازی توی جدول Game
        game_name = game_data.get('name')
        try:
            game = Game.objects.get(name=game_name)
        except Game.DoesNotExist:
            # اگه بازی وجود نداشت، بازی جدید بساز
            game_serializer = GameSerializer(data=game_data)
            game_serializer.is_valid(raise_exception=True)
            game = game_serializer.save()

        # چک کردن اینکه بازی قبلاً به کافه اضافه نشده
        if CafeGame.objects.filter(cafe=cafe, game=game).exists():
            return Response(
                {"error": "این بازی قبلاً به این کافه اضافه شده است."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # اضافه کردن بازی به CafeGame
        cafe_game = CafeGame.objects.create(
            cafe=cafe,
            game=game,
            count=count,
            in_use=0
        )

        # برگرداندن پاسخ با CafeGameSerializer
        return Response(CafeGameSerializer(cafe_game).data, status=status.HTTP_201_CREATED)

    def update(self, request, cafe_id=None, pk=None):
        cafe = get_object_or_404(Cafe, cafe_id=cafe_id)
        self.check_user_permission(request.user, cafe)

        cafe_game = get_object_or_404(CafeGame, cafe_id=cafe_id, cafe_game_id=pk)

        serializer = CafeGameEditSerializer(cafe_game, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({"status": "Game count updated", "count": cafe_game.count})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, cafe_id=None, pk=None):
        cafe = get_object_or_404(Cafe, cafe_id=cafe_id)
        self.check_user_permission(request.user, cafe)

        cafe_game = get_object_or_404(CafeGame, cafe_id=cafe_id, cafe_game_id=pk)
        cafe_game.delete()
        return Response({"status": "Game deleted successfully"}, status=status.HTTP_204_NO_CONTENT)

    def check_user_permission(self, user, cafe):
        if user.cafe != cafe:
            raise PermissionDenied("You are not authorized to access this cafe")


class TableViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def list(self, request, cafe_id=None):
        cafe = get_object_or_404(Cafe, cafe_id=cafe_id)
        self.check_user_permission(request.user, cafe)

        tables = Table.objects.filter(cafe=cafe)
        serializer = TableSerializer(tables, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def check_user_permission(self, user, cafe):
        if user.cafe != cafe:
            raise PermissionDenied("You are not authorized to access this cafe")
        