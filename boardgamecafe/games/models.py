from django.db import models


class Game(models.Model):
    game_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    year_published = models.CharField(max_length=10, null=True, blank=True)
    min_players = models.IntegerField(null=True, blank=True)
    max_players = models.IntegerField(null=True, blank=True)
    play_time_minutes = models.IntegerField(null=True, blank=True)
    min_age = models.IntegerField(null=True, blank=True)
    users_rated = models.IntegerField(null=True, blank=True)
    rating_average = models.FloatField(null=True, blank=True)
    bgg_rank = models.IntegerField(null=True, blank=True)
    complexity_average = models.CharField(null=True, blank=True)
    owned_users = models.IntegerField(null=True, blank=True)
    mechanics = models.JSONField(default=list, blank=True)
    domains = models.JSONField(default=list, blank=True, null=True)
    description = models.TextField(default='', null=True, blank=True)
    image_url = models.URLField(null=True, blank=True)

    def __str__(self):
        return self.name
