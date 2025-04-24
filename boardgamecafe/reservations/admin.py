from django.contrib import admin
from reservations.models import Session, Reservation, SessionCustomer, SessionGame

admin.site.register(Reservation)
admin.site.register(Session)
admin.site.register(SessionCustomer)
admin.site.register(SessionGame)
