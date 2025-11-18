"""
Test Data Factories for JWT Authentication System

This file contains factory classes for generating test data using the factory_boy library.
Factories provide a convenient way to create model instances with realistic data for testing.

Purpose:
- Generate test users with realistic data
- Create user profiles for testing
- Provide consistent test data across test suite
- Simplify test setup and teardown
- Support data-driven testing approaches

Factories:
- UserFactory: Creates regular user instances with fake data
- AdminUserFactory: Creates admin/staff user instances
- UserProfileFactory: Creates user profile instances with related users

Features:
- Automatic sequential username generation
- Faker integration for realistic data
- Related object creation (user with profile)
- Customizable field values
- Support for bulk data generation

Usage Examples:
    # Create a single user
    user = UserFactory()
    
    # Create user with specific data
    user = UserFactory(username='testuser', email='test@example.com')
    
    # Create admin user
    admin = AdminUserFactory()
    
    # Create user with profile
    profile = UserProfileFactory()
    
    # Create multiple users
    users = UserFactory.create_batch(10)

Benefits:
- Reduces test code duplication
- Ensures consistent test data
- Simplifies complex object creation
- Improves test readability
- Speeds up test development
"""

import factory
from django.contrib.auth.models import User
from .models import UserProfile

class UserFactory(factory.django.DjangoModelFactory):
    """Factory for creating User instances"""
    
    class Meta:
        model = User
    
    username = factory.Sequence(lambda n: f"user{n}")
    email = factory.LazyAttribute(lambda obj: f"{obj.username}@example.com")
    first_name = factory.Faker('first_name')
    last_name = factory.Faker('last_name')
    is_active = True
    is_staff = False
    is_superuser = False

class AdminUserFactory(UserFactory):
    """Factory for creating admin User instances"""
    
    username = factory.Sequence(lambda n: f"admin{n}")
    is_staff = True
    is_superuser = True

class UserProfileFactory(factory.django.DjangoModelFactory):
    """Factory for creating UserProfile instances"""
    
    class Meta:
        model = UserProfile
    
    user = factory.SubFactory(UserFactory)
    bio = factory.Faker('text', max_nb_chars=200)
    phone = factory.Faker('phone_number')
    is_verified = False