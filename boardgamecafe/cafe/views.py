# cafe/views.py
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from .models import Cafe, CafeGame, Table
from .permissions import IsCafeOwner
from .serializers import CafeGameSerializer, AddNewGameToCafeSerializer, CafeGameEditSerializer, TableSerializer, \
    CafeSerializer
from django.shortcuts import get_object_or_404
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from games.serializers import GameSerializer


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

        serializer = AddNewGameToCafeSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        cafe_game = serializer.save()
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

    @action(detail=False, methods=['get'], url_path='details/(?P<cafe_game_id>\d+)')
    def game_details(self, request, cafe_game_id=None):
        """Get detailed information about a game by cafe_game_id"""
        cafe = request.user.cafe
        if not cafe:
            return Response(
                {"error": "User is not associated with any cafe"}, 
                status=status.HTTP_403_FORBIDDEN
            )

        cafe_game = get_object_or_404(CafeGame, cafe=cafe, cafe_game_id=cafe_game_id)
        game = cafe_game.game

        serializer = GameSerializer(game)
        return Response(serializer.data)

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

    @swagger_auto_schema(
        request_body=TableSerializer,
        responses={
            201: openapi.Response("میز با موفقیت ایجاد شد", TableSerializer),
            400: "داده‌های ارسال‌شده نامعتبر هستند.",
            403: "شما مجاز به دسترسی به این کافه نیستید.",
            404: "کافه‌ای با این شناسه پیدا نشد.",
        }
    )
    def create(self, request, cafe_id=None):
        user = request.user

        cafe = get_object_or_404(Cafe, cafe_id=cafe_id)
        self.check_user_permission(user, cafe)

        serializer = TableSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(cafe=cafe)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    def destroy(self, request, cafe_id=None, pk=None):
        user = request.user
        cafe = get_object_or_404(Cafe, cafe_id=cafe_id)
        self.check_user_permission(user, cafe)

        try:
            table = Table.objects.get(pk=pk, cafe=cafe)
        except Table.DoesNotExist:
            return Response(
                {"detail": "میزی با این مشخصات در این کافه یافت نشد."},
                status=status.HTTP_404_NOT_FOUND
            )

        table.delete()
        return Response(
            {"detail": "میز با موفقیت حذف شد."},
            status=status.HTTP_204_NO_CONTENT
        )


    def check_user_permission(self, user, cafe):
        if user.cafe != cafe:
            raise PermissionDenied("شما مجاز به دسترسی به این کافه نیستید.")


class CafeViewSet(ViewSet):
    permission_classes = [permissions.IsAuthenticated, IsCafeOwner]

    @action(detail=True, methods=['patch'], url_path='update-hourly-rate')
    def update_hourly_rate(self, request, pk=None):
        try:
            cafe = Cafe.objects.get(cafe_id=pk)
        except Cafe.DoesNotExist:
            return Response({"error": "کافه یافت نشد"}, status=status.HTTP_404_NOT_FOUND)

        hourly_rate = request.data.get('hourly_rate')
        if hourly_rate is None:
            return Response({"error": "hourly_rate الزامی است"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            cafe.hourly_rate = float(hourly_rate)
            cafe.save()
            serializer = CafeSerializer(cafe)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except ValueError:
            return Response({"error": "مقدار hourly_rate نامعتبر است"}, status=status.HTTP_400_BAD_REQUEST)


