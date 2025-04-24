from django.db import models
from cafe.models import Cafe


class Game(models.Model):
    game_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    year_published = models.IntegerField(null=True, blank=True)
    min_players = models.IntegerField(null=True, blank=True)
    max_players = models.IntegerField(null=True, blank=True)
    play_time_minutes = models.IntegerField(null=True, blank=True)
    min_age = models.IntegerField(null=True, blank=True)
    users_rated = models.IntegerField(null=True, blank=True)
    rating_average = models.FloatField(null=True, blank=True)
    bgg_rank = models.IntegerField(null=True, blank=True)
    complexity_average = models.FloatField(null=True, blank=True)
    owned_users = models.IntegerField(null=True, blank=True)
    mechanics = models.CharField(max_length=255, blank=True, default='')
    domains = models.CharField(max_length=255, blank=True, default='')
    description = models.TextField(default='')

    def __str__(self):
        return self.name


class CafeGame(models.Model):
    cafe_game_id = models.AutoField(primary_key=True)
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE)
    game = models.ForeignKey(Game, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.game.name} at {self.cafe.name}"
