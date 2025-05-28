# users/models.py
from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models


class CustomUserManager(UserManager):
    def create_user(self, username, email, password=None, **extra_fields):
        if not email:
            raise ValueError('ایمیل باید وارد شود.')
        if self.filter(email=email).exists():
            raise ValueError('این ایمیل قبلاً استفاده شده است.')
        return super().create_user(username, email, password, **extra_fields)

    def create_superuser(self, username, email, password=None, **extra_fields):
        if not email:
            raise ValueError('ایمیل باید وارد شود.')
        if self.filter(email=email).exists():
            raise ValueError('این ایمیل قبلاً استفاده شده است.')
        return super().create_superuser(username, email, password, **extra_fields)


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'ادمین'
        CAFE_OWNER = 'صاحب کافه'
        EMPLOYEE = 'کارمند'

    user_id = models.AutoField(primary_key=True)
    cafe = models.ForeignKey('cafe.Cafe', on_delete=models.CASCADE, null=True, blank=True)
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.EMPLOYEE,  # Default to 'کارمند'
    )

    objects = CustomUserManager()

    def __str__(self):
        return self.username

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['email'], name='unique_email')
        ]
