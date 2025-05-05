# cafe/models.py
from django.core.validators import MinValueValidator
from django.db import models
from django.contrib.auth.models import AbstractUser
from games.models import Game


class Cafe(models.Model):
    cafe_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=255, blank=True, null=True)
    hourly_rate = models.DecimalField(max_digits=20, decimal_places=2)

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
        unique_together = [['cafe','game']]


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

# class MenuItem(models.Model):
#     menu_item_id = models.AutoField(primary_key=True)
#     cafe = models.ForeignKey('Cafe', on_delete=models.CASCADE)
#     name = models.CharField(max_length=100)
#     description = models.TextField(blank=True, null=True)
#     price = models.DecimalField(max_digits=10, decimal_places=2)
#     image_url = models.URLField(blank=True, null=True)
#
#     def __str__(self):
#         return f"{self.name} at {self.cafe.name}"


# class SessionMenuItem(models.Model):
#     session_menu_item_id = models.AutoField(primary_key=True)
#     session = models.ForeignKey('Session', on_delete=models.CASCADE)
#     menu_item = models.ForeignKey('MenuItem', on_delete=models.CASCADE)
#     quantity = models.IntegerField(default=1)
#     item_price_at_time = models.DecimalField(max_digits=10, decimal_places=2)
#
#     def __str__(self):
#         return f"{self.quantity} x {self.menu_item.name} in session {self.session.session_id}"
#
#     def save(self, *args, **kwargs):
#         if not self.item_price_at_time:
#             self.item_price_at_time = self.menu_item.price
#         super().save(*args, **kwargs)
