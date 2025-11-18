"""
Pytest Configuration and Fixtures for JWT Authentication Project

This file contains pytest configuration and shared fixtures for testing the
JWT authentication system. It provides reusable test components and setup
for consistent testing across the project.

Purpose:
- Define reusable pytest fixtures for common test objects
- Configure test environment and database setup
- Provide authenticated clients for API testing
- Create test users and profiles for testing
- Simplify test setup and reduce code duplication

Fixtures:
- api_client: REST API client for testing endpoints
- user: Regular test user instance
- admin_user: Admin/staff user instance
- user_profile: User profile with test data
- authenticated_client: API client with JWT authentication
- admin_client: API client with admin authentication

Features:
- Automatic test database setup
- JWT token generation for authenticated requests
- User and profile creation with realistic data
- Admin user creation for permission testing
- API client configuration for REST testing

Usage:
    def test_something(user, authenticated_client):
        # user and authenticated_client are automatically provided
        response = authenticated_client.get('/api/endpoint/')
        assert response.status_code == 200

Benefits:
- Reduces test code duplication
- Ensures consistent test setup
- Simplifies authentication testing
- Provides clean test isolation
- Speeds up test development

Test Database:
- Uses separate test database
- Automatically created and destroyed
- Isolated from development data
- Fast in-memory SQLite for testing
"""

import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from authentication.models import UserProfile

@pytest.fixture
def api_client():
    """Fixture for API client"""
    return APIClient()

@pytest.fixture
def user():
    """Fixture for creating a test user"""
    return User.objects.create_user(
        username='testuser',
        email='test@example.com',
        password='testpass123',
        first_name='Test',
        last_name='User'
    )

@pytest.fixture
def admin_user():
    """Fixture for creating an admin user"""
    return User.objects.create_superuser(
        username='admin',
        email='admin@example.com',
        password='adminpass123'
    )

@pytest.fixture
def user_profile(user):
    """Fixture for creating a user profile"""
    profile, created = UserProfile.objects.get_or_create(user=user)
    profile.bio = "Test bio"
    profile.phone = "1234567890"
    profile.save()
    return profile

@pytest.fixture
def authenticated_client(api_client, user):
    """Fixture for authenticated API client"""
    refresh = RefreshToken.for_user(user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client

@pytest.fixture
def admin_client(api_client, admin_user):
    """Fixture for admin authenticated API client"""
    refresh = RefreshToken.for_user(admin_user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client