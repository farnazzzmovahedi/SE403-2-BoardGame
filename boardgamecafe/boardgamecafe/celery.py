import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'boardgamecafe.settings')

app = Celery('boardgamecafe')

# Read config from Django settings, using CELERY_ prefix
app.config_from_object('django.conf:settings', namespace='CELERY')

# Autodiscover tasks.py in apps
app.autodiscover_tasks()