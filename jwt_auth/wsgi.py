"""
WSGI Configuration for JWT Authentication Project

This file contains the WSGI (Web Server Gateway Interface) configuration for the
JWT authentication Django project. WSGI is the standard interface between
web servers and Python web applications.

Purpose:
- Provides WSGI application callable for production deployment
- Configures Django application for WSGI-compatible web servers
- Handles HTTP requests in production environments

Deployment Servers:
- Apache with mod_wsgi
- Nginx with uWSGI or Gunicorn
- Any WSGI-compatible web server

Usage:
- Production deployment with web servers
- Integration with reverse proxies
- Scaling with multiple worker processes

The 'application' variable is the WSGI callable that web servers use
to communicate with the Django application.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jwt_auth.settings')

application = get_wsgi_application()
