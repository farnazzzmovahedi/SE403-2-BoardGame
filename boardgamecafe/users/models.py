from django.contrib.auth.models import AbstractUser
from django.db import models


# class Role(models.Model):
#     name = models.CharField(max_length=20, unique=True, primary_key=True)
#
#     def __str__(self):
#         return self.name
#
#
# class User(AbstractUser):
#     user_id = models.AutoField(primary_key=True)
#     cafe = models.ForeignKey('Cafe', on_delete=models.CASCADE, null=True, blank=True)
#     role = models.ForeignKey(Role, on_delete=models.CASCADE, default='کارمند')  # مقدار پیش‌فرض
#
#     def __str__(self):
#         return self.username

class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'ادمین', 'ادمین'
        CAFE_OWNER = 'صاحب کافه', 'صاحب کافه'
        EMPLOYEE = 'کارمند', 'کارمند'

    user_id = models.AutoField(primary_key=True)
    cafe = models.ForeignKey('cafe.Cafe', on_delete=models.CASCADE, null=True, blank=True)
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.EMPLOYEE,  # Default to 'کارمند'
    )

    def __str__(self):
        return self.username