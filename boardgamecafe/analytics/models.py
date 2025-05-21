# analytics/models.py
from django.db import models
from django.utils import timezone
from cafe.models import Cafe
from games.models import Game


class GameUsage(models.Model):
    game_usage_id = models.AutoField(primary_key=True)
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE)
    game = models.ForeignKey(Game, on_delete=models.CASCADE)
    usage_date = models.DateTimeField()
    created_at = models.DateTimeField(default=timezone.now)

    def str(self):
        return f"Usage of {self.game.name} at {self.cafe.name}"
