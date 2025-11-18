"""
ASGI Configuration for JWT Authentication Project

This file contains the ASGI (Asynchronous Server Gateway Interface) configuration
for the JWT authentication Django project. ASGI is the successor to WSGI and
supports both synchronous and asynchronous Python web applications.

Purpose:
- Provides ASGI application callable for modern deployment
- Supports WebSockets, HTTP/2, and long-lived connections
- Enables asynchronous request handling
- Future-proof deployment configuration

ASGI Features:
- WebSocket support for real-time features
- HTTP/2 protocol support
- Asynchronous view handling
- Background task processing
- Server-sent events

Deployment Servers:
- Daphne (Django Channels)
- Uvicorn
- Hypercorn
- Any ASGI-compatible server

Usage:
- Modern production deployments
- Real-time applications
- High-performance async applications

The 'application' variable is the ASGI callable that servers use
to communicate with the Django application.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jwt_auth.settings')

application = get_asgi_application()
