from django.contrib.auth.models import AbstractUser
from django.db import models


class Role(models.Model):
    name = models.CharField(max_length=20, unique=True, primary_key=True)

    def __str__(self):
        return self.name


class User(AbstractUser):
    user_id = models.AutoField(primary_key=True)
    cafe = models.ForeignKey('Cafe', on_delete=models.CASCADE, null=True, blank=True)
    role = models.ForeignKey(Role, on_delete=models.CASCADE, default='کارمند')  # مقدار پیش‌فرض

    def __str__(self):
        return self.username
