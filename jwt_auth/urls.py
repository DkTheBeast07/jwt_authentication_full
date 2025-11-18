"""
Main URL Configuration for JWT Authentication Project

This is the root URL configuration file that defines the main routing structure
for the entire JWT authentication Django project. It maps URL patterns to
appropriate views and includes sub-URL configurations from individual apps.

Purpose:
- Define the main URL routing structure for the project
- Include authentication app URLs for API and web interfaces
- Set up admin panel access
- Configure root URL redirects
- Organize URL namespaces for different functionalities

URL Structure:
- /admin/ - Django admin interface
- /api/auth/ - REST API endpoints for authentication
- /auth/ - Web interface for authentication (login, register, dashboard)
- / - Root URL redirects to login page

Routing Features:
- RESTful API endpoints for mobile/SPA applications
- Traditional web interface for browser users
- Admin panel for user management
- Automatic redirect for unauthenticated users

Security:
- All authentication endpoints include proper security measures
- Rate limiting applied to sensitive endpoints
- CSRF protection for web forms
- JWT token authentication for API endpoints

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

def home_redirect(request):
    return redirect('login_page')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('authentication.urls')),
    path('auth/', include('authentication.urls')),
    path('', home_redirect, name='home'),
]
