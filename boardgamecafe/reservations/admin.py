# reservations/admin.py
from django.contrib import admin
from .models import Reservation, Session, SessionCustomer, SessionGame


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('reservation_id', 'table')


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ('session_id', 'table', 'reservation', 'start_time', 'end_time')


# @admin.register(ReservationStatus)
# class ReservationStatusAdmin(admin.ModelAdmin):
#     list_display = ('name', )
#     search_fields = ('name',)


@admin.register(SessionCustomer)
class SessionCustomerAdmin(admin.ModelAdmin):
    list_display = ('customer_id', 'session')


@admin.register(SessionGame)
class SessionGameAdmin(admin.ModelAdmin):
    list_display = ('session_game_id', 'session')