"""
Django Management Command for Creating Test Users

This file contains a custom Django management command that creates test users
for development and testing purposes. It provides a convenient way to populate
the database with sample user data.

Purpose:
- Create test users for development and testing
- Generate admin users for administrative access
- Populate user profiles with sample data
- Provide consistent test data across environments
- Simplify development setup process

Command Features:
- Creates configurable number of test users
- Automatically creates admin superuser
- Generates realistic user profiles
- Provides feedback on user creation
- Handles existing user conflicts gracefully

Usage:
    python manage.py create_test_users
    python manage.py create_test_users --count 10

Arguments:
    --count: Number of test users to create (default: 5)

Created Users:
- admin (superuser): username='admin', password='admin123'
- testuser1-N: username='testuser1', password='testpass123'

User Profiles:
- Each user gets an automatically created profile
- Profiles include bio and phone number
- Profiles are marked as verified for testing

Security Note:
This command is for development/testing only. Do not use in production
with default passwords.
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from authentication.models import UserProfile

class Command(BaseCommand):
    help = 'Create test users for development'

    def add_arguments(self, parser):
        parser.add_argument(
            '--count',
            type=int,
            default=5,
            help='Number of test users to create'
        )

    def handle(self, *args, **options):
        count = options['count']
        
        # Create admin user
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser(
                username='admin',
                email='admin@example.com',
                password='admin123'
            )
            self.stdout.write(
                self.style.SUCCESS(f'Created admin user: {admin.username}')
            )
        
        # Create test users
        for i in range(1, count + 1):
            username = f'testuser{i}'
            if not User.objects.filter(username=username).exists():
                user = User.objects.create_user(
                    username=username,
                    email=f'test{i}@example.com',
                    password='testpass123',
                    first_name=f'Test{i}',
                    last_name='User'
                )
                
                # Update profile
                profile = user.auth_profile
                profile.bio = f'This is test user {i}'
                profile.phone = f'123456789{i}'
                profile.save()
                
                self.stdout.write(
                    self.style.SUCCESS(f'Created test user: {user.username}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'User {username} already exists')
                )
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created test users!')
        )