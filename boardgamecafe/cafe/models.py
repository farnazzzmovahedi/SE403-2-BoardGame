# cafe/models.py
from django.db import models
from django.utils import timezone
from django.contrib.auth.models import AbstractUser


class Role(models.Model):
    name = models.CharField(max_length=20, unique=True, primary_key=True)

    def __str__(self):
        return self.name


class TableStatus(models.Model):
    name = models.CharField(max_length=20, unique=True, primary_key=True)

    def __str__(self):
        return self.name


class ReservationStatus(models.Model):
    name = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return self.name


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


class Cafe(models.Model):
    cafe_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=255, blank=True, null=True)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.name


class User(AbstractUser):
    user_id = models.AutoField(primary_key=True)
    cafe = models.ForeignKey('Cafe', on_delete=models.CASCADE, null=True, blank=True)
    role = models.ForeignKey(Role, on_delete=models.CASCADE, default='کارمند')  # مقدار پیش‌فرض

    def __str__(self):
        return self.username


class Table(models.Model):
    table_id = models.AutoField(primary_key=True)
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE)
    status = models.ForeignKey(TableStatus, on_delete=models.CASCADE, default='در دسترس')
    table_number = models.IntegerField()
    capacity = models.IntegerField()

    def __str__(self):
        return f"{self.table_number} - {self.cafe.name}"


class Reservation(models.Model):
    reservation_id = models.AutoField(primary_key=True)
    table = models.ForeignKey(Table, on_delete=models.CASCADE)
    customer_name = models.CharField(max_length=100)
    customer_phone = models.CharField(max_length=50)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    number_of_people = models.IntegerField()
    status = models.ForeignKey(ReservationStatus, on_delete=models.CASCADE, default='رزرو شده')
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Reservation by {self.customer_name}"


class Session(models.Model):
    session_id = models.AutoField(primary_key=True)
    table = models.ForeignKey(Table, on_delete=models.CASCADE)
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE, null=True, blank=True)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Session at {self.table}"

    def calculate_duration(self):
        if self.end_time:
            return (self.end_time - self.start_time).total_seconds() / 3600
        return 0


class CafeGame(models.Model):
    cafe_game_id = models.AutoField(primary_key=True)
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE)
    game = models.ForeignKey(Game, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.game.name} at {self.cafe.name}"


class Invoice(models.Model):
    invoice_id = models.AutoField(primary_key=True)
    session = models.ForeignKey(Session, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    def __str__(self):
        return f"Invoice {self.invoice_id} for session {self.session.session_id}"

    def save(self, *args, **kwargs):
        if not self.total_amount:
            self.total_amount = self.calculate_total()
        super().save(*args, **kwargs)

    def calculate_total(self):
        base_cost = self.session.calculate_duration() * self.session.table.cafe.hourly_rate
        return base_cost * (1 - self.discount_percent / 100)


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

    def __str__(self):
        return f"{self.name} at {self.cafe.name}"


class SessionGame(models.Model):
    session_game_id = models.AutoField(primary_key=True)
    session = models.ForeignKey('Session', on_delete=models.CASCADE)
    cafe_game = models.ForeignKey('CafeGame', on_delete=models.CASCADE)

    def __str__(self):
        return f"Session {self.session.session_id} - Game {self.cafe_game.game.name}"


class SessionMenuItem(models.Model):
    session_menu_item_id = models.AutoField(primary_key=True)
    session = models.ForeignKey('Session', on_delete=models.CASCADE)
    menu_item = models.ForeignKey('MenuItem', on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    item_price_at_time = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.menu_item.name} in session {self.session.session_id}"

    def save(self, *args, **kwargs):
        if not self.item_price_at_time:
            self.item_price_at_time = self.menu_item.price
        super().save(*args, **kwargs)


class GameUsage(models.Model):
    game_usage_id = models.AutoField(primary_key=True)
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE)
    game = models.ForeignKey(Game, on_delete=models.CASCADE)
    usage_date = models.DateTimeField()
    created_at = models.DateTimeField(default=timezone.now)

    def str(self):
        return f"Usage of {self.game.name} at {self.cafe.name}"