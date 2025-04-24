# cafe/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser


class Cafe(models.Model):
    cafe_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=255, blank=True, null=True)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.name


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


