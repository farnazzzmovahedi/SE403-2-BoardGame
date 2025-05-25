from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .models import Game
from .serializers import GameSerializer
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

class GameViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticatedOrReadOnly]

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter(
                'search', openapi.IN_QUERY,
                description="Search games by name",
                type=openapi.TYPE_STRING
            )
        ]
    )
    def list(self, request):
        """Return all games or a filtered list based on search query."""
        query = request.query_params.get('search', '')

        games = Game.objects.filter(name__icontains=query) if query else Game.objects.all()
        serializer = GameSerializer(games, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
