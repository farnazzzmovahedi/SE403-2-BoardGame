# cafe/views.py
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .serializers import CafeGameSerializer, AddNewGameToCafeSerializer
from django.http import Http404
from rest_framework.response import Response
from rest_framework.views import APIView
from cafe.models import CafeGame
from games.serializers import GameSerializer


class CafeGamesView(APIView):
    def post(self, request, cafe_id):  # اضافه کردن cafe_id به پارامترهای تابع
        try:
            cafe_games = CafeGame.objects.filter(cafe_id=cafe_id)
            games = [cafe_game.game for cafe_game in cafe_games]
            serializer = GameSerializer(games, many=True)
            return Response(serializer.data)
        except CafeGame.DoesNotExist:
            raise Http404("Cafe or games not found")


class AddGameToCafeView(generics.CreateAPIView):
    queryset = CafeGame.objects.all()
    serializer_class = CafeGameSerializer
    permission_classes = [IsAuthenticated]


class AddNewGameToCafeView(generics.CreateAPIView):
    queryset = CafeGame.objects.all()
    serializer_class = AddNewGameToCafeSerializer
    permission_classes = [IsAuthenticated]
