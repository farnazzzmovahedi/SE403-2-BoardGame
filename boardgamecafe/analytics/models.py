# analytics/models.py
from enum import Enum

from django.db import models

from cafe.models import Cafe
from games.models import Game


class GameUsage(models.Model):
    game_usage_id = models.AutoField(primary_key=True)
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE)
    game = models.ForeignKey(Game, on_delete=models.CASCADE)
    usage_date = models.DateTimeField()

    def __str__(self):
        return f"Usage of {self.game.name} at {self.cafe.name}"


class PeriodType(str, Enum):
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"
