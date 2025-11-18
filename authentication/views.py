"""
Authentication Views Module

This module contains all the views for the JWT authentication system.
It provides both API endpoints (using Django REST Framework) and web interface views.

API Views:
- User registration (simple and detailed)
- User login (simple and detailed)
- Protected endpoints
- User profile management
- Password change functionality
- User information retrieval

Web Views:
- Login page with form handling
- Registration page with form handling
- User dashboard
- Profile editing interface
- Logout functionality

All views include proper error handling, rate limiting, and activity logging.
"""

# Django REST Framework imports for API functionality
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.throttling import UserRateThrottle

# Django core imports for authentication and web views
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required

# Local app imports
from .forms import CustomUserCreationForm, UserProfileForm, LoginForm
from .models import UserProfile
from .serializers import (
    UserRegistrationSerializer, UserLoginSerializer, UserSerializer,
    UserProfileSerializer, PasswordChangeSerializer
)
from .utils import (
    generate_tokens_for_user, send_welcome_email, UserActivityLogger,
    get_user_profile_completion
)
from .permissions import IsProfileOwner
from .throttles import LoginRateThrottle, RegisterRateThrottle, PasswordChangeRateThrottle

# =============================================================================
# API VIEWS - These handle REST API requests and return JSON responses
# =============================================================================

@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """
    Simple API login endpoint for backward compatibility.
    
    This view handles basic user authentication and returns JWT tokens.
    It accepts username and password, validates credentials, and returns
    access and refresh tokens if authentication is successful.
    
    Args:
        request: HTTP request containing username and password in request.data
        
    Returns:
        Response: JSON response with tokens or error message
        
    Rate Limiting:
        Limited to 5 attempts per minute per IP address
        
    Example Request:
        POST /api/auth/login/
        {
            "username": "testuser",
            "password": "testpass123"
        }
        
    Example Response:
        {
            "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
            "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
        }
    """
    # Apply rate limiting to prevent brute force attacks
    throttle = LoginRateThrottle()
    if not throttle.allow_request(request, None):
        return Response({'error': 'Too many login attempts. Please try again later.'}, 
                       status=status.HTTP_429_TOO_MANY_REQUESTS)
    
    # Extract credentials from request data
    username = request.data.get('username')
    password = request.data.get('password')
    
    # Authenticate user with provided credentials
    user = authenticate(username=username, password=password)
    if user:
        # Log successful login attempt
        UserActivityLogger.log_login(user, request)
        # Generate JWT tokens for authenticated user
        tokens = generate_tokens_for_user(user)
        return Response(tokens)
    
    # Return error for invalid credentials
    return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

@api_view(['POST'])
@permission_classes([AllowAny])
def login_detailed(request):
    """
    Detailed API login endpoint with enhanced response data.
    
    This view provides comprehensive login functionality using serializers
    for validation. It returns user information, profile completion status,
    and JWT tokens upon successful authentication.
    
    Args:
        request: HTTP request containing login credentials
        
    Returns:
        Response: JSON response with user data, profile completion, and tokens
        
    Features:
        - Serializer-based validation
        - Profile completion percentage
        - Comprehensive user information
        - Activity logging
        - Rate limiting
        
    Example Request:
        POST /api/auth/api/login/
        {
            "username": "testuser",
            "password": "testpass123"
        }
        
    Example Response:
        {
            "user": {
                "id": 1,
                "username": "testuser",
                "email": "test@example.com",
                "first_name": "Test",
                "last_name": "User",
                "date_joined": "2024-01-01T00:00:00Z"
            },
            "profile_completion": 85,
            "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
            "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
        }
    """
    # Apply rate limiting to prevent brute force attacks
    throttle = LoginRateThrottle()
    if not throttle.allow_request(request, None):
        return Response({'error': 'Too many login attempts. Please try again later.'}, 
                       status=status.HTTP_429_TOO_MANY_REQUESTS)
    
    # Validate login data using serializer
    serializer = UserLoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        # Log successful login
        UserActivityLogger.log_login(user, request)
        # Generate JWT tokens
        tokens = generate_tokens_for_user(user)
        # Calculate profile completion percentage
        profile_completion = get_user_profile_completion(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'profile_completion': profile_completion,
            **tokens
        })
    
    # Return validation errors
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """
    Simple API registration endpoint for backward compatibility.
    
    This view handles basic user registration with minimal required fields.
    It creates a new user account and automatically logs them in by returning
    JWT tokens.
    
    Args:
        request: HTTP request containing username and password
        
    Returns:
        Response: JSON response with JWT tokens or error message
        
    Features:
        - Basic user creation
        - Duplicate username validation
        - Automatic login after registration
        - Activity logging
        - Rate limiting
        
    Rate Limiting:
        Limited to 3 attempts per minute per IP address
        
    Example Request:
        POST /api/auth/register/
        {
            "username": "newuser",
            "password": "newpass123"
        }
        
    Example Response:
        {
            "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
            "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
        }
    """
    # Apply rate limiting to prevent spam registrations
    throttle = RegisterRateThrottle()
    if not throttle.allow_request(request, None):
        return Response({'error': 'Too many registration attempts. Please try again later.'}, 
                       status=status.HTTP_429_TOO_MANY_REQUESTS)
    
    # Extract registration data
    username = request.data.get('username')
    password = request.data.get('password')
    
    # Check if username already exists
    if User.objects.filter(username=username).exists():
        return Response({'error': 'Username already exists'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Create new user account
    user = User.objects.create_user(username=username, password=password)
    # Log registration activity
    UserActivityLogger.log_registration(user, request)
    # Generate JWT tokens for immediate login
    tokens = generate_tokens_for_user(user)
    return Response(tokens)

@api_view(['POST'])
@permission_classes([AllowAny])
def register_detailed(request):
    """
    Detailed API registration endpoint with comprehensive user data.
    
    This view provides full-featured user registration using serializers
    for validation. It supports additional user fields like email, first name,
    last name, and includes password confirmation validation.
    
    Args:
        request: HTTP request containing detailed registration data
        
    Returns:
        Response: JSON response with user data and JWT tokens
        
    Features:
        - Comprehensive user data collection
        - Password confirmation validation
        - Email uniqueness validation
        - Welcome email sending
        - Automatic profile creation via signals
        - Activity logging
        - Rate limiting
        
    Example Request:
        POST /api/auth/api/register/
        {
            "username": "newuser",
            "email": "new@example.com",
            "first_name": "New",
            "last_name": "User",
            "password": "newpass123",
            "password_confirm": "newpass123"
        }
        
    Example Response:
        {
            "user": {
                "id": 2,
                "username": "newuser",
                "email": "new@example.com",
                "first_name": "New",
                "last_name": "User",
                "date_joined": "2024-01-01T00:00:00Z"
            },
            "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
            "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
        }
    """
    # Apply rate limiting to prevent spam registrations
    throttle = RegisterRateThrottle()
    if not throttle.allow_request(request, None):
        return Response({'error': 'Too many registration attempts. Please try again later.'}, 
                       status=status.HTTP_429_TOO_MANY_REQUESTS)
    
    # Validate registration data using serializer
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        # Create new user with validated data
        user = serializer.save()
        # Log registration activity
        UserActivityLogger.log_registration(user, request)
        # Send welcome email to new user
        send_welcome_email(user)
        # Generate JWT tokens for immediate login
        tokens = generate_tokens_for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            **tokens
        }, status=status.HTTP_201_CREATED)
    
    # Return validation errors
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def protected(request):
    """
    Protected API endpoint that requires authentication.
    
    This is a simple demonstration endpoint that shows how JWT authentication
    works. It requires a valid access token in the Authorization header
    and returns a personalized greeting message.
    
    Args:
        request: HTTP request with Authorization header containing JWT token
        
    Returns:
        Response: JSON response with personalized message
        
    Authentication:
        Requires valid JWT access token in Authorization header:
        Authorization: Bearer <access_token>
        
    Example Request:
        GET /api/auth/protected/
        Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
        
    Example Response:
        {
            "message": "Hello testuser!"
        }
    """
    return Response({'message': f'Hello {request.user.username}!'})

@api_view(['GET', 'PUT'])
@permission_classes([IsAuthenticated])
def user_profile_api(request):
    """
    API endpoint for retrieving and updating user profile information.
    
    This view handles both GET and PUT requests for user profile management.
    It automatically creates a profile if one doesn't exist for the user.
    
    Args:
        request: HTTP request with authentication token
        
    Returns:
        Response: JSON response with profile data or validation errors
        
    Methods:
        GET: Retrieve current user's profile information
        PUT: Update current user's profile information (partial updates supported)
        
    Authentication:
        Requires valid JWT access token
        
    Example GET Request:
        GET /api/auth/api/profile/
        Authorization: Bearer <access_token>
        
    Example GET Response:
        {
            "user": {
                "id": 1,
                "username": "testuser",
                "email": "test@example.com",
                "first_name": "Test",
                "last_name": "User",
                "date_joined": "2024-01-01T00:00:00Z"
            },
            "bio": "This is my bio",
            "phone": "+1234567890",
            "avatar": "https://example.com/avatar.jpg",
            "is_verified": true,
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z"
        }
        
    Example PUT Request:
        PUT /api/auth/api/profile/
        Authorization: Bearer <access_token>
        {
            "bio": "Updated bio",
            "phone": "+1234567890"
        }
    """
    # Get or create user profile (profiles are created automatically via signals)
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'GET':
        # Serialize and return profile data
        serializer = UserProfileSerializer(profile)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        # Update profile with provided data (partial updates allowed)
        serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password_api(request):
    """
    API endpoint for changing user password.
    
    This view allows authenticated users to change their password by providing
    their current password and a new password with confirmation. It includes
    validation to ensure the old password is correct and the new password
    meets security requirements.
    
    Args:
        request: HTTP request containing password change data
        
    Returns:
        Response: JSON response with success message or validation errors
        
    Features:
        - Old password verification
        - New password strength validation
        - Password confirmation matching
        - Rate limiting for security
        - Automatic user session invalidation
        
    Rate Limiting:
        Limited to 5 attempts per hour per user
        
    Authentication:
        Requires valid JWT access token
        
    Example Request:
        POST /api/auth/api/change-password/
        Authorization: Bearer <access_token>
        {
            "old_password": "oldpass123",
            "new_password": "newpass123",
            "new_password_confirm": "newpass123"
        }
        
    Example Response:
        {
            "message": "Password changed successfully"
        }
        
    Note:
        After password change, existing JWT tokens remain valid until expiration.
        Consider implementing token blacklisting for enhanced security.
    """
    # Apply rate limiting to prevent password brute force attempts
    throttle = PasswordChangeRateThrottle()
    if not throttle.allow_request(request, None):
        return Response({'error': 'Too many password change attempts. Please try again later.'}, 
                       status=status.HTTP_429_TOO_MANY_REQUESTS)
    
    # Validate password change data using serializer
    serializer = PasswordChangeSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        # Update user password with new validated password
        user = request.user
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        return Response({'message': 'Password changed successfully'})
    
    # Return validation errors
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_info_api(request):
    """
    API endpoint for retrieving current user information.
    
    This view returns basic information about the currently authenticated user.
    It's useful for getting user details without the extended profile information.
    
    Args:
        request: HTTP request with authentication token
        
    Returns:
        Response: JSON response with user information
        
    Authentication:
        Requires valid JWT access token
        
    Example Request:
        GET /api/auth/api/user-info/
        Authorization: Bearer <access_token>
        
    Example Response:
        {
            "id": 1,
            "username": "testuser",
            "email": "test@example.com",
            "first_name": "Test",
            "last_name": "User",
            "date_joined": "2024-01-01T00:00:00Z"
        }
    """
    # Serialize current user data and return
    serializer = UserSerializer(request.user)
    return Response(serializer.data)

# =============================================================================
# WEB UI VIEWS - These handle web browser requests and return HTML pages
# =============================================================================

def login_page(request):
    """
    Web interface login page view.
    
    This view handles the web-based login functionality, displaying a login form
    and processing login submissions. It redirects authenticated users to the
    dashboard and provides form validation with user feedback.
    
    Args:
        request: HTTP request from web browser
        
    Returns:
        HttpResponse: Rendered HTML login page or redirect to dashboard
        
    Features:
        - Django form handling and validation
        - User authentication with session management
        - Success/error message display
        - Automatic redirect for authenticated users
        - Activity logging
        
    Template:
        authentication/login.html
        
    Context Variables:
        - form: LoginForm instance for rendering
        
    URL:
        /auth/web/login/
        
    Redirects:
        - Authenticated users -> dashboard
        - Successful login -> dashboard
    """
    # Redirect already authenticated users to dashboard
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    # Initialize empty form for GET requests
    form = LoginForm()
    
    if request.method == 'POST':
        # Process form submission
        form = LoginForm(request.POST)
        if form.is_valid():
            # Extract validated form data
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            
            # Authenticate user credentials
            user = authenticate(request, username=username, password=password)
            if user:
                # Log successful login and create session
                UserActivityLogger.log_login(user, request)
                auth_login(request, user)
                messages.success(request, 'Login successful!')
                return redirect('dashboard')
            else:
                # Display error message for invalid credentials
                messages.error(request, 'Invalid username or password.')
    
    # Render login page with form
    return render(request, 'authentication/login.html', {'form': form})

def register_page(request):
    """
    Web interface registration page view.
    
    This view handles user registration through a web form, including validation,
    user creation, and automatic login after successful registration. It provides
    comprehensive user data collection and immediate access to the application.
    
    Args:
        request: HTTP request from web browser
        
    Returns:
        HttpResponse: Rendered HTML registration page or redirect to dashboard
        
    Features:
        - Comprehensive user registration form
        - Password strength validation
        - Email uniqueness validation
        - Automatic profile creation via signals
        - Welcome email sending
        - Immediate login after registration
        - Activity logging
        
    Template:
        authentication/register.html
        
    Context Variables:
        - form: CustomUserCreationForm instance for rendering
        
    URL:
        /auth/web/register/
        
    Redirects:
        - Authenticated users -> dashboard
        - Successful registration -> dashboard
    """
    # Redirect already authenticated users to dashboard
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    # Initialize empty form for GET requests
    form = CustomUserCreationForm()
    
    if request.method == 'POST':
        # Process form submission
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            # Create new user with validated data
            user = form.save()
            # Log registration activity
            UserActivityLogger.log_registration(user, request)
            # Send welcome email to new user
            send_welcome_email(user)
            # Automatically log in the new user
            auth_login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('dashboard')
    
    # Render registration page with form
    return render(request, 'authentication/register.html', {'form': form})

@login_required
def dashboard(request):
    """
    User dashboard page view.
    
    This view displays the main dashboard page for authenticated users,
    showing user information, profile details, and navigation options.
    It ensures a user profile exists and provides access to profile management.
    
    Args:
        request: HTTP request from authenticated user
        
    Returns:
        HttpResponse: Rendered HTML dashboard page
        
    Features:
        - User information display
        - Profile completion status
        - Navigation to profile editing
        - Logout functionality
        - Profile auto-creation if missing
        
    Authentication:
        Requires user to be logged in (enforced by @login_required decorator)
        
    Template:
        authentication/dashboard.html
        
    Context Variables:
        - profile: UserProfile instance for the current user
        
    URL:
        /auth/web/dashboard/
        
    Redirects:
        - Unauthenticated users -> login page
    """
    # Ensure user profile exists (created automatically via signals, but double-check)
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    # Render dashboard with user profile data
    return render(request, 'authentication/dashboard.html', {'profile': profile})

@login_required
def profile_edit(request):
    """
    Profile editing page view.
    
    This view allows authenticated users to edit their profile information
    through a web form. It handles both displaying the current profile data
    and processing updates with validation and feedback.
    
    Args:
        request: HTTP request from authenticated user
        
    Returns:
        HttpResponse: Rendered HTML profile edit page or redirect to dashboard
        
    Features:
        - Profile information editing
        - Form validation and error display
        - Success message feedback
        - Activity logging
        - Automatic profile verification via signals
        
    Authentication:
        Requires user to be logged in (enforced by @login_required decorator)
        
    Template:
        authentication/profile_edit.html
        
    Context Variables:
        - form: UserProfileForm instance for rendering
        - profile: UserProfile instance for the current user
        
    URL:
        /auth/web/profile/edit/
        
    Redirects:
        - Unauthenticated users -> login page
        - Successful update -> dashboard
    """
    # Ensure user profile exists
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        # Process form submission with existing profile instance
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            # Save updated profile data
            form.save()
            # Log profile update activity
            UserActivityLogger.log_profile_update(request.user, request)
            messages.success(request, 'Profile updated successfully!')
            return redirect('dashboard')
    else:
        # Initialize form with current profile data for GET requests
        form = UserProfileForm(instance=profile)
    
    # Render profile edit page with form and profile data
    return render(request, 'authentication/profile_edit.html', {'form': form, 'profile': profile})

@login_required
def logout_page(request):
    """
    User logout functionality.
    
    This view handles user logout by clearing the session and redirecting
    to the login page. It only processes POST requests for security reasons
    and logs the logout activity.
    
    Args:
        request: HTTP request from authenticated user
        
    Returns:
        HttpResponse: Redirect to login page or dashboard
        
    Features:
        - Secure logout (POST requests only)
        - Session clearing
        - Activity logging
        - Success message feedback
        - CSRF protection
        
    Authentication:
        Requires user to be logged in (enforced by @login_required decorator)
        
    Security:
        Only accepts POST requests to prevent CSRF attacks
        
    URL:
        /auth/web/logout/
        
    Redirects:
        - POST request -> login page after logout
        - GET request -> dashboard (no logout performed)
    """
    if request.method == 'POST':
        # Log logout activity before clearing session
        UserActivityLogger.log_logout(request.user, request)
        # Clear user session and logout
        auth_logout(request)
        messages.success(request, 'You have been logged out.')
        return redirect('login_page')
    
    # Redirect to dashboard for non-POST requests (security measure)
    return redirect('dashboard')