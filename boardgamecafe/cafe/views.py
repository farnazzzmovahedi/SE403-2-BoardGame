# cafe/views.py
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .serializers import CafeGameSerializer, AddNewGameToCafeSerializer, CafeGameEditSerializer
from django.http import Http404
from rest_framework.response import Response
from rest_framework.views import APIView
from cafe.models import CafeGame, Cafe
from games.serializers import GameSerializer
from rest_framework import status
from django.core.exceptions import ObjectDoesNotExist
from .models import Game


class ShowCafeGamesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, cafe_id):
        try:
            cafe = Cafe.objects.get(cafe_id=cafe_id)
        except Cafe.DoesNotExist:
            return Response({"error": "Cafe not found"}, status=status.HTTP_404_NOT_FOUND)

        user = request.user
        if not (user.cafe == cafe):
            return Response({"error": "You are not authorized to view this cafe's games"}, status=status.HTTP_403_FORBIDDEN)

        cafe_games = CafeGame.objects.filter(cafe_id=cafe_id).select_related('game')
        if not cafe_games.exists():
            return Response({"error": "No games found for this cafe"}, status=status.HTTP_404_NOT_FOUND)

        serializer = CafeGameSerializer(cafe_games, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class AddGameToCafeView(generics.CreateAPIView):
    queryset = CafeGame.objects.all()
    serializer_class = CafeGameSerializer
    permission_classes = [IsAuthenticated]


class AddNewGameToCafeView(generics.CreateAPIView):
    queryset = CafeGame.objects.all()
    serializer_class = AddNewGameToCafeSerializer
    permission_classes = [IsAuthenticated]


class EditCafeGameView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, cafe_id, game_name):
        try:
            cafe = Cafe.objects.get(cafe_id=cafe_id)
        except Cafe.DoesNotExist:
            return Response({"error": "Cafe not found"}, status=status.HTTP_404_NOT_FOUND)

        user = request.user
        if not (user.cafe == cafe):
            return Response({"error": "You are not authorized to edit this cafe"}, status=status.HTTP_403_FORBIDDEN)

        try:
            cafe_game = CafeGame.objects.get(cafe_id=cafe_id, game__name=game_name)
        except ObjectDoesNotExist:
            return Response({"error": "Game not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = CafeGameEditSerializer(cafe_game, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({"status": "Game count updated", "count": cafe_game.count}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteCafeGameView(APIView):
    permission_classes = [IsAuthenticated]  # فقط کاربران لاگین‌شده

    def delete(self, request, cafe_id, game_name):
        # پیدا کردن کافه
        try:
            cafe = Cafe.objects.get(cafe_id=cafe_id)
        except Cafe.DoesNotExist:
            return Response({"error": "Cafe not found"}, status=status.HTTP_404_NOT_FOUND)

        # چک کردن اینکه کاربر به کافه ربط داره و نقشش owner یا employee است
        user = request.user
        if not (user.cafe == cafe):
            return Response({"error": "You are not authorized to delete this game"}, status=status.HTTP_403_FORBIDDEN)

        # پیدا کردن CafeGame
        try:
            cafe_game = CafeGame.objects.get(cafe_id=cafe_id, game__name=game_name)
        except ObjectDoesNotExist:
            return Response({"error": "Game not found"}, status=status.HTTP_404_NOT_FOUND)

        # حذف CafeGame
        cafe_game.delete()
        return Response({"status": "Game deleted successfully"}, status=status.HTTP_200_OK)