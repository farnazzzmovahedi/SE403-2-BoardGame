from django.db import models

# Create your models here.

# cafe/models.py
from django.db import models
from django.utils import timezone

# جدول Games (برای کامل کردن روابط CafeGame و GameUsage)
class Game(models.Model):
    game_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(default=timezone.now)

    def str(self):
        return self.name

# جدول Cafes
class Cafe(models.Model):
    cafe_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    def str(self):
        return self.name

# جدول Users
class User(models.Model):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('owner', 'Owner'),
        ('staff', 'Staff'),
    )
    user_id = models.AutoField(primary_key=True)
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE, null=True, blank=True)
    username = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=255)  # بهتره از auth جنگو استفاده بشه
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    created_at = models.DateTimeField(default=timezone.now)

    def str(self):
        return self.username

# جدول Table
class Table(models.Model):
    STATUS_CHOICES = (
        ('available', 'Available'),
        ('in_use', 'In Use'),
        ('reserved', 'Reserved'),
    )
    table_id = models.AutoField(primary_key=True)
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE)
    table_number = models.IntegerField()
    capacity = models.IntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    created_at = models.DateTimeField(default=timezone.now)

    def str(self):
        return f"{self.table_number} - {self.cafe.name}"

# جدول Reservation
class Reservation(models.Model):
    STATUS_CHOICES = (
        ('reserved', 'Reserved'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    )
    reservation_id = models.AutoField(primary_key=True)
    table = models.ForeignKey(Table, on_delete=models.CASCADE)
    customer_name = models.CharField(max_length=100)
    customer_phone = models.CharField(max_length=50)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    number_of_people = models.IntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='reserved')

    def str(self):
        return f"Reservation by {self.customer_name}"

# جدول Session
class Session(models.Model):
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('ended', 'Ended'),
    )
    session_id = models.AutoField(primary_key=True)
    table = models.ForeignKey(Table, on_delete=models.CASCADE)
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(default=timezone.now)

    def str(self):
        return f"Session at {self.table}"

# جدول CafeGame
class CafeGame(models.Model):
    cafe_game_id = models.AutoField(primary_key=True)
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE)
    game = models.ForeignKey(Game, on_delete=models.CASCADE)

    def str(self):
        return f"{self.game.name} at {self.cafe.name}"


# جدول GameUsage
class GameUsage(models.Model):
    game_usage_id = models.AutoField(primary_key=True)
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE)
    game = models.ForeignKey(Game, on_delete=models.CASCADE)
    usage_date = models.DateTimeField()
    created_at = models.DateTimeField(default=timezone.now)

    def str(self):
        return f"Usage of {self.game.name} at {self.cafe.name}"

# جدول Invoice
class Invoice(models.Model):
    invoice_id = models.AutoField(primary_key=True)
    session = models.ForeignKey(Session, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2)
    assigned_at = models.DateTimeField(default=timezone.now)

    def str(self):
        return f"Invoice {self.invoice_id} for session {self.session.session_id}"


class SessionCustomer(models.Model):
    customer_id = models.AutoField(primary_key=True)
    session = models.ForeignKey('Session', on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    join_time = models.DateTimeField()
    leave_time = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} in session {self.session.session_id}"


class MenuItem(models.Model):
    menu_item_id = models.AutoField(primary_key=True)
    cafe = models.ForeignKey('Cafe', on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image_url = models.URLField(blank=True, null=True)
    assigned_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.name} at {self.cafe.name}"


class SessionGame(models.Model):
    session_game_id = models.AutoField(primary_key=True)
    session = models.ForeignKey('Session', on_delete=models.CASCADE)
    cafe_game = models.ForeignKey('CafeGame', on_delete=models.CASCADE)
    assigned_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Session {self.session.session_id} - Game {self.cafe_game.game.name}"


class SessionMenuItem(models.Model):
    session_menu_item_id = models.AutoField(primary_key=True)
    session = models.ForeignKey('Session', on_delete=models.CASCADE)
    menu_item = models.ForeignKey('MenuItem', on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    assigned_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.quantity} x {self.menu_item.name} in session {self.session.session_id}"