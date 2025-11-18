"""
Authentication App Configuration Module

This module contains the Django app configuration for the JWT authentication system.
It handles app initialization, signal registration, and other app-level settings.

Configuration:
- AuthenticationConfig: Main app configuration class

Features:
- Automatic signal registration when app is ready
- Proper field type configuration
- App metadata and settings

Signal Registration:
- Imports and registers all signal handlers when Django starts
- Ensures signals are connected before any model operations
- Critical for automatic profile creation and management
"""

from django.apps import AppConfig


class AuthenticationConfig(AppConfig):
    """
    Django app configuration for the authentication application.
    
    This class configures the authentication app and handles initialization
    tasks like signal registration. It's automatically loaded by Django
    when the app is included in INSTALLED_APPS.
    
    Attributes:
        default_auto_field: Default primary key field type for models
        name: App name (must match the app directory name)
        
    Methods:
        ready(): Called when Django has finished loading the app
        
    Configuration:
        - Uses BigAutoField for primary keys (Django 3.2+ default)
        - Registers signal handlers on app startup
        - Ensures proper app initialization order
        
    Signal Registration:
        The ready() method imports the signals module, which automatically
        registers all signal handlers using the @receiver decorator.
        
    Usage:
        This class is automatically used by Django when 'authentication'
        is listed in INSTALLED_APPS in settings.py.
    """
    
    # Default primary key field type for models in this app
    default_auto_field = 'django.db.models.BigAutoField'
    
    # App name (must match directory name)
    name = 'authentication'
    
    def ready(self):
        """
        Perform initialization tasks when the app is ready.
        
        This method is called by Django after the app has been loaded
        and all models have been imported. It's the appropriate place
        to register signal handlers and perform other initialization.
        
        Tasks Performed:
            1. Import and register signal handlers
            2. Ensure signals are connected before model operations
            3. Set up any app-level configurations
            
        Signal Import:
            Importing the signals module automatically registers all
            signal handlers decorated with @receiver. This ensures:
            - UserProfile creation when User is created
            - Profile verification automation
            - Activity logging
            - Email notifications
            
        Error Handling:
            If signal registration fails, Django will raise an error
            during startup, preventing the app from running with
            incomplete functionality.
        """
        # Import signals module to register all signal handlers
        # This must be done in ready() to ensure proper initialization order
        import authentication.signals
