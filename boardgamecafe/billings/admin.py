# billings/admin.py
from django.contrib import admin
from billings.models import Invoice

admin.site.register(Invoice)
