from rest_framework import generics
from games.models import Game
from games.serializers import GameSerializer


class GameListView(generics.ListAPIView):
    queryset = Game.objects.all()
    serializer_class = GameSerializer
