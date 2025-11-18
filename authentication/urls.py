"""
Authentication URL Configuration Module

This module defines URL patterns for the JWT authentication system.
It includes both API endpoints and web interface routes with proper
organization and RESTful design.

URL Categories:
- API Endpoints: RESTful API for mobile/SPA applications
- Web Interface: Traditional web pages for browser users
- ViewSet Routes: Advanced REST API with full CRUD operations

API Endpoints:
- Simple authentication (backward compatibility)
- Detailed authentication (enhanced features)
- User profile management
- Password change functionality
- User information retrieval

Web Interface:
- Login/logout pages
- Registration page
- User dashboard
- Profile editing

ViewSet Routes:
- User management with advanced features
- Profile management with completion tracking
- RESTful operations (GET, POST, PUT, DELETE)
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from .viewsets import UserViewSet, UserProfileViewSet

# Create DRF router for ViewSet-based API endpoints
# This automatically generates RESTful URL patterns
router = DefaultRouter()
router.register(r'users', UserViewSet)  # /api/v1/users/
router.register(r'profiles', UserProfileViewSet)  # /api/v1/profiles/

urlpatterns = [
    # =================================================================
    # SIMPLE API ENDPOINTS (Backward Compatibility)
    # =================================================================
    # These endpoints provide basic authentication functionality
    # with minimal request/response data for legacy clients
    
    path('login/', views.login, name='login'),
    # POST /api/auth/login/ - Simple login with username/password
    # Returns: {"refresh": "...", "access": "..."}
    
    path('register/', views.register, name='register'),
    # POST /api/auth/register/ - Simple registration with username/password
    # Returns: {"refresh": "...", "access": "..."}
    
    path('protected/', views.protected, name='protected'),
    # GET /api/auth/protected/ - Test endpoint requiring authentication
    # Returns: {"message": "Hello username!"}
    
    # =================================================================
    # ENHANCED API ENDPOINTS (Full Features)
    # =================================================================
    # These endpoints provide comprehensive functionality with
    # detailed request/response data and advanced features
    
    path('api/register/', views.register_detailed, name='register_detailed'),
    # POST /api/auth/api/register/ - Detailed registration with full user data
    # Accepts: username, email, first_name, last_name, password, password_confirm
    # Returns: user data + tokens
    
    path('api/login/', views.login_detailed, name='login_detailed'),
    # POST /api/auth/api/login/ - Detailed login with user info and profile completion
    # Returns: user data + profile_completion + tokens
    
    path('api/profile/', views.user_profile_api, name='user_profile_api'),
    # GET/PUT /api/auth/api/profile/ - User profile management
    # GET: Returns complete profile data
    # PUT: Updates profile fields (partial updates supported)
    
    path('api/change-password/', views.change_password_api, name='change_password_api'),
    # POST /api/auth/api/change-password/ - Secure password change
    # Requires: old_password, new_password, new_password_confirm
    
    path('api/user-info/', views.user_info_api, name='user_info_api'),
    # GET /api/auth/api/user-info/ - Current user information
    # Returns: basic user data without profile details
    
    # =================================================================
    # VIEWSET ROUTES (Advanced REST API)
    # =================================================================
    # These routes provide full CRUD operations with advanced features
    # Generated automatically by DRF router
    
    path('api/v1/', include(router.urls)),
    # Includes:
    # GET /api/auth/api/v1/users/ - List users (filtered to current user)
    # GET /api/auth/api/v1/users/me/ - Current user with profile completion
    # GET /api/auth/api/v1/profiles/ - Profile management
    # GET /api/auth/api/v1/profiles/completion/ - Profile completion percentage
    # POST /api/auth/api/v1/profiles/verify/ - Manual profile verification (admin)
    
    # =================================================================
    # WEB INTERFACE ENDPOINTS (Browser UI)
    # =================================================================
    # These endpoints serve HTML pages for traditional web browsers
    # with forms, templates, and session-based authentication
    
    path('web/login/', views.login_page, name='login_page'),
    # GET/POST /auth/web/login/ - Web login page with form
    # Displays login form and handles form submission
    
    path('web/register/', views.register_page, name='register_page'),
    # GET/POST /auth/web/register/ - Web registration page with form
    # Displays registration form with additional fields
    
    path('web/dashboard/', views.dashboard, name='dashboard'),
    # GET /auth/web/dashboard/ - User dashboard (requires login)
    # Shows user information, profile status, and navigation
    
    path('web/profile/edit/', views.profile_edit, name='profile_edit'),
    # GET/POST /auth/web/profile/edit/ - Profile editing page (requires login)
    # Form for updating bio, phone, and other profile information
    
    path('web/logout/', views.logout_page, name='logout_page'),
    # POST /auth/web/logout/ - Logout functionality (requires login)
    # Clears session and redirects to login page
]