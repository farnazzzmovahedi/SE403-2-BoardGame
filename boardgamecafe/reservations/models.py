from django.db import models
from django.utils import timezone
from cafe.models import Cafe, Table, CafeGame


class ReservationStatus(models.Model):
    name = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return self.name


class Reservation(models.Model):
    reservation_id = models.AutoField(primary_key=True)
    table = models.ForeignKey(Table, on_delete=models.CASCADE)
    customer_name = models.CharField(max_length=100)
    customer_phone = models.CharField(max_length=50)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField(null=True, blank=True)
    number_of_people = models.IntegerField()
    cafe_game = models.ForeignKey('cafe.CafeGame', on_delete=models.CASCADE, null=True, blank=True)
    status = models.ForeignKey(ReservationStatus, on_delete=models.CASCADE, default='رزرو شده')
    created_at = models.DateTimeField(default=timezone.now)
    alert_sent = models.BooleanField(default=False)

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


class SessionCustomer(models.Model):
    customer_id = models.AutoField(primary_key=True)
    session = models.ForeignKey('Session', on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    join_time = models.DateTimeField()
    leave_time = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} in session {self.session.session_id}"


class SessionGame(models.Model):
    session_game_id = models.AutoField(primary_key=True)
    session = models.ForeignKey('Session', on_delete=models.CASCADE)
    cafe_game = models.ForeignKey('cafe.CafeGame', on_delete=models.CASCADE)

    def __str__(self):
        return f"Session {self.session.session_id} - Game {self.cafe_game.game.name}"
