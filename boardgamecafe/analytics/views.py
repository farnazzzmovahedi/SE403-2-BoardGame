# analytics/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Count
from .models import GameUsage
from cafe.models import CafeGame


class GameUsageCountView(APIView):
    def get(self, request):
        # Check if user is associated with a cafe
        user = request.user
        cafe = getattr(user, 'cafe', None)
        if not cafe:
            return Response({"error": "User is not associated with any cafe"}, status=status.HTTP_403_FORBIDDEN)

        # Count usage per game for the user's cafe
        usage_counts = GameUsage.objects.filter(cafe=cafe).values('game').annotate(
            usage_count=Count('game')
        ).order_by('-usage_count')

        # Build response with CafeGame details
        result = []
        for usage in usage_counts:
            game_id = usage['game']
            usage_count = usage['usage_count']
            try:
                # Find matching CafeGame
                cafe_game = CafeGame.objects.get(cafe=cafe, game__id=game_id)
                result.append({
                    'cafe_game_id': cafe_game.cafe_game_id,
                    'game_name': cafe_game.game.name,
                    'cafe_name': cafe.name,
                    'usage_count': usage_count
                })
            except CafeGame.DoesNotExist:
                # Skip if no matching CafeGame is found
                continue

        return Response(result, status=status.HTTP_200_OK)