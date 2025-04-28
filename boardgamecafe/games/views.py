from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .models import Game
from .serializers import GameSerializer

class GameViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticatedOrReadOnly]

    def list(self, request):
        """Return all games or a filtered list based on search query."""
        query = request.query_params.get('search', '')

        if query:
            games = Game.objects.filter(name__icontains=query)
        else:
            games = Game.objects.none()

        serializer = GameSerializer(games, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
