# cafe/admin.py
from django.contrib import admin
from .models import Cafe, Table, User, Reservation, Session, CafeGame, GameUsage, Invoice, Game, SessionCustomer, MenuItem, SessionGame, SessionMenuItem

admin.site.register(Cafe)
admin.site.register(Table)
admin.site.register(User)
admin.site.register(Reservation)
admin.site.register(Session)
admin.site.register(CafeGame)
admin.site.register(GameUsage)
admin.site.register(Invoice)
admin.site.register(Game)
admin.site.register(SessionCustomer)
admin.site.register(MenuItem)
admin.site.register(SessionGame)
admin.site.register(SessionMenuItem)