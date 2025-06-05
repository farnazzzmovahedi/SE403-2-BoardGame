# analytics/admin.py
from django.contrib import admin

from analytics.models import GameUsage

admin.site.register(GameUsage)
