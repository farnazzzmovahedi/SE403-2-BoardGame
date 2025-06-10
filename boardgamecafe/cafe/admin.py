# cafe/admin.py
from django.contrib import admin
from .models import Cafe, CafeGame, Table

admin.site.register(Cafe)
admin.site.register(CafeGame)
admin.site.register(Table)
