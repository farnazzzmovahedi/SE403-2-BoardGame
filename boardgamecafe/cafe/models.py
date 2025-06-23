# cafe/models.py
from django.core.validators import MinValueValidator
from django.db import models
from django.contrib.auth.models import AbstractUser
from games.models import Game


class Cafe(models.Model):
    cafe_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=255, blank=True, null=True)
    hourly_rate = models.FloatField()

    def __str__(self):
        return self.name


class CafeGame(models.Model):
    cafe_game_id = models.AutoField(primary_key=True)
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE)
    game = models.ForeignKey(Game, on_delete=models.CASCADE)
    count = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    in_use = models.IntegerField(default=0, validators=[MinValueValidator(0)])  # مقدار پیش‌فرض 0

    def __str__(self):
        return f"{self.game.name} at {self.cafe.name}"

    class Meta:
        unique_together = [['cafe', 'game']]


class TableStatus(models.Model):
    name = models.CharField(max_length=20, unique=True, primary_key=True)

    def __str__(self):
        return self.name


class Table(models.Model):
    table_id = models.AutoField(primary_key=True)
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE)
    status = models.ForeignKey(TableStatus, on_delete=models.CASCADE, default='در دسترس')
    table_number = models.IntegerField()
    capacity = models.IntegerField()

    def __str__(self):
        return f"{self.table_number} - {self.cafe.name}"
