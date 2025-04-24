from django.http import Http404
from rest_framework.response import Response
from rest_framework.views import APIView
from games.models import CafeGame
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
