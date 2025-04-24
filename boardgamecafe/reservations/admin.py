from django.contrib import admin
from reservations.models import Session, Reservation, Table, SessionCustomer, SessionGame

admin.site.register(Table)
admin.site.register(Reservation)
admin.site.register(Session)
admin.site.register(SessionCustomer)
admin.site.register(SessionGame)
