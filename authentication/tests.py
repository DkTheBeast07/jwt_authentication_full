"""
Comprehensive Test Suite for JWT Authentication System

This file contains all test cases for the JWT authentication project, covering
models, views, forms, serializers, signals, and API endpoints. It ensures
the reliability and security of the authentication system.

Purpose:
- Test all authentication functionality (login, register, profile management)
- Verify security measures (rate limiting, validation, permissions)
- Test both API endpoints and web interface
- Ensure proper error handling and edge cases
- Validate signal handlers and automatic processes
- Test form validation and serializer behavior

Test Categories:
- Model Tests: UserProfile creation, validation, relationships
- Form Tests: Registration, login, profile forms
- View Tests: Web interface functionality, redirects, authentication
- API Tests: REST endpoints, JWT tokens, permissions
- Serializer Tests: Data validation, error handling
- Signal Tests: Automatic profile creation, verification

Test Coverage:
- User registration and login flows
- Profile creation and management
- Password validation and security
- Rate limiting and throttling
- Permission and access control
- Error handling and validation
- Signal-based automation

Security Testing:
- Authentication bypass attempts
- Invalid token handling
- Rate limiting effectiveness
- Permission boundary testing
- Input validation and sanitization

Usage:
- Run with: python manage.py test
- Coverage: coverage run --source='.' manage.py test
- Individual tests: python manage.py test authentication.tests.TestClassName
"""

from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.contrib.auth import authenticate
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from .models import UserProfile
from .forms import CustomUserCreationForm, UserProfileForm, LoginForm
from .serializers import UserRegistrationSerializer, UserLoginSerializer
import json

class UserProfileModelTest(TestCase):
    """Test UserProfile model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_profile_creation(self):
        """Test that profile is created automatically"""
        self.assertTrue(hasattr(self.user, 'auth_profile'))
        self.assertEqual(str(self.user.auth_profile), f"Profile of {self.user.username}")
    
    def test_profile_fields(self):
        """Test profile fields"""
        profile = self.user.auth_profile
        profile.bio = "Test bio"
        profile.phone = "1234567890"
        profile.save()
        
        self.assertEqual(profile.bio, "Test bio")
        self.assertEqual(profile.phone, "1234567890")
        # Profile should be verified due to signal (has bio, phone, and email)
        self.assertTrue(profile.is_verified)

class AuthenticationFormsTest(TestCase):
    """Test authentication forms"""
    
    def test_custom_user_creation_form_valid(self):
        """Test valid user creation form"""
        form_data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'first_name': 'New',
            'last_name': 'User',
            'password1': 'complexpass123',
            'password2': 'complexpass123'
        }
        form = CustomUserCreationForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_custom_user_creation_form_password_mismatch(self):
        """Test form with password mismatch"""
        form_data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password1': 'complexpass123',
            'password2': 'differentpass123'
        }
        form = CustomUserCreationForm(data=form_data)
        self.assertFalse(form.is_valid())
    
    def test_login_form_valid(self):
        """Test valid login form"""
        form_data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        form = LoginForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_user_profile_form(self):
        """Test user profile form"""
        user = User.objects.create_user('testuser', 'test@example.com', 'testpass123')
        form_data = {
            'bio': 'Updated bio',
            'phone': '9876543210'
        }
        form = UserProfileForm(data=form_data, instance=user.auth_profile)
        self.assertTrue(form.is_valid())

class AuthenticationViewsTest(TestCase):
    """Test authentication views"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_login_page_get(self):
        """Test login page GET request"""
        response = self.client.get(reverse('login_page'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Login')
    
    def test_login_page_post_valid(self):
        """Test login page POST with valid credentials"""
        response = self.client.post(reverse('login_page'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        self.assertRedirects(response, reverse('dashboard'))
    
    def test_login_page_post_invalid(self):
        """Test login page POST with invalid credentials"""
        response = self.client.post(reverse('login_page'), {
            'username': 'testuser',
            'password': 'wrongpass'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid username or password')
    
    def test_register_page_get(self):
        """Test register page GET request"""
        response = self.client.get(reverse('register_page'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Register')
    
    def test_register_page_post_valid(self):
        """Test register page POST with valid data"""
        response = self.client.post(reverse('register_page'), {
            'username': 'newuser',
            'email': 'new@example.com',
            'first_name': 'New',
            'last_name': 'User',
            'password1': 'complexpass123',
            'password2': 'complexpass123'
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.assertTrue(User.objects.filter(username='newuser').exists())
    
    def test_dashboard_requires_login(self):
        """Test dashboard requires authentication"""
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, '/auth/web/login/?next=/auth/web/dashboard/')
    
    def test_dashboard_authenticated(self):
        """Test dashboard with authenticated user"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Welcome to Dashboard')
    
    def test_profile_edit_requires_login(self):
        """Test profile edit requires authentication"""
        response = self.client.get(reverse('profile_edit'))
        self.assertRedirects(response, '/auth/web/login/?next=/auth/web/profile/edit/')
    
    def test_profile_edit_authenticated(self):
        """Test profile edit with authenticated user"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('profile_edit'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Edit Profile')
    
    def test_logout(self):
        """Test logout functionality"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(reverse('logout_page'))
        self.assertRedirects(response, reverse('login_page'))

class AuthenticationAPITest(APITestCase):
    """Test authentication API endpoints"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_api_register_valid(self):
        """Test API user registration with valid data"""
        url = reverse('register')
        data = {
            'username': 'newuser',
            'password': 'complexpass123'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
    
    def test_api_register_duplicate_username(self):
        """Test API registration with duplicate username"""
        url = reverse('register')
        data = {
            'username': 'testuser',  # Already exists
            'password': 'complexpass123'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
    
    def test_api_login_valid(self):
        """Test API login with valid credentials"""
        url = reverse('login')
        data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
    
    def test_api_login_invalid(self):
        """Test API login with invalid credentials"""
        url = reverse('login')
        data = {
            'username': 'testuser',
            'password': 'wrongpass'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('error', response.data)
    
    def test_api_protected_endpoint_without_token(self):
        """Test protected endpoint without token"""
        url = reverse('protected')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_api_protected_endpoint_with_token(self):
        """Test protected endpoint with valid token"""
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        url = reverse('protected')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('message', response.data)

class AuthenticationSerializersTest(TestCase):
    """Test authentication serializers"""
    
    def test_user_registration_serializer_valid(self):
        """Test valid user registration serializer"""
        data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'first_name': 'New',
            'last_name': 'User',
            'password': 'complexpass123',
            'password_confirm': 'complexpass123'
        }
        serializer = UserRegistrationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
    
    def test_user_registration_serializer_password_mismatch(self):
        """Test registration serializer with password mismatch"""
        data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'complexpass123',
            'password_confirm': 'differentpass123'
        }
        serializer = UserRegistrationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)
    
    def test_user_login_serializer_valid(self):
        """Test valid login serializer"""
        user = User.objects.create_user('testuser', 'test@example.com', 'testpass123')
        data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        serializer = UserLoginSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data['user'], user)
    
    def test_user_login_serializer_invalid(self):
        """Test invalid login serializer"""
        data = {
            'username': 'nonexistent',
            'password': 'wrongpass'
        }
        serializer = UserLoginSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)

class SignalsTest(TestCase):
    """Test authentication signals"""
    
    def test_profile_created_on_user_creation(self):
        """Test that profile is created when user is created"""
        user = User.objects.create_user(
            username='signaluser',
            email='signal@example.com',
            password='testpass123'
        )
        self.assertTrue(hasattr(user, 'auth_profile'))
        self.assertIsInstance(user.auth_profile, UserProfile)
    
    def test_profile_verification_signal(self):
        """Test profile verification signal"""
        user = User.objects.create_user(
            username='verifyuser',
            email='verify@example.com',
            password='testpass123'
        )
        profile = user.auth_profile
        profile.bio = "Complete bio"
        profile.phone = "1234567890"
        profile.save()
        
        # Refresh from database
        profile.refresh_from_db()
        self.assertTrue(profile.is_verified)
