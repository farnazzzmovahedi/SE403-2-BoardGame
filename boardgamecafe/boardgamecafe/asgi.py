"""
ASGI config for boardgamecafe project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import cafe.routing  # replace with your actual app name

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'boardgamecafe.settings')

# Set up Django application for HTTP
django_asgi_app = get_asgi_application()

# Set up application for both HTTP and WebSocket protocols
application = ProtocolTypeRouter({
    "http": django_asgi_app,  # Traditional Django views
    "websocket": AuthMiddlewareStack(
        URLRouter(
            cafe.routing.websocket_urlpatterns  # Your app’s WebSocket routes
        )
    ),
})
