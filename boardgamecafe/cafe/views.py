# cafe/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .serializers import UserSerializer, GameSerializer
from rest_framework import generics
from .models import Game, CafeGame
from django.http import Http404

class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        serializer = UserSerializer(user)
        return Response(serializer.data)



class GameListView(generics.ListAPIView):
    queryset = Game.objects.all()
    serializer_class = GameSerializer


class CafeGamesView(APIView):
    def post(self, request):

        cafe_id = request.data.get('cafe_id')
        if not cafe_id:
            return Response({"error": "cafe_id is required"}, status=400)

        try:
            # گرفتن بازی‌های کافه با آیدی داده‌شده
            cafe_games = CafeGame.objects.filter(cafe_id=cafe_id)
            games = [cafe_game.game for cafe_game in cafe_games]
            serializer = GameSerializer(games, many=True)
            return Response(serializer.data)
        except CafeGame.DoesNotExist:
            raise Http404("Cafe or games not found")