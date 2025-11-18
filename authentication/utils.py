"""
Authentication Utilities Module

This module contains utility functions and classes for the JWT authentication system.
It provides common functionality used across views, signals, and other components.

Functions:
- generate_tokens_for_user: Create JWT tokens for a user
- send_welcome_email: Send welcome email to new users
- validate_password_strength: Check password security requirements
- get_user_profile_completion: Calculate profile completion percentage
- is_profile_complete: Check if user profile is sufficiently complete
- get_user_display_name: Get user's preferred display name

Classes:
- UserActivityLogger: Centralized logging for user activities

Features:
- JWT token generation and management
- Email notification system
- Password security validation
- Profile completion tracking
- Activity logging and monitoring
- User display name formatting
"""

from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken
import logging

# Initialize logger for this module
logger = logging.getLogger(__name__)

def generate_tokens_for_user(user):
    """
    Generate JWT access and refresh tokens for a user.
    
    This function creates a new refresh token and corresponding access token
    for the specified user. The tokens are used for API authentication.
    
    Args:
        user (User): Django User instance to generate tokens for
        
    Returns:
        dict: Dictionary containing 'refresh' and 'access' token strings
        
    Example:
        tokens = generate_tokens_for_user(user)
        # Returns: {
        #     'refresh': 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...',
        #     'access': 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...'
        # }
        
    Token Lifetimes:
        - Access token: Configured in settings (default: 60 minutes)
        - Refresh token: Configured in settings (default: 24 hours)
        
    Usage:
        - User login (API and web)
        - User registration with auto-login
        - Token refresh operations
    """
    # Create refresh token for the user
    refresh = RefreshToken.for_user(user)
    
    # Return both refresh and access tokens as strings
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }

def send_welcome_email(user):
    """
    Send welcome email to newly registered user.
    
    This function sends a welcome email to new users after successful
    registration. It includes error handling and logging for email
    delivery tracking.
    
    Args:
        user (User): Django User instance to send welcome email to
        
    Returns:
        bool: True if email was sent successfully, False otherwise
        
    Requirements:
        - User must have a valid email address
        - Email backend must be configured in Django settings
        - DEFAULT_FROM_EMAIL must be set in settings
        
    Configuration:
        To enable actual email sending, uncomment the send_mail() call
        and ensure proper email backend configuration in settings.py
        
    Example:
        success = send_welcome_email(new_user)
        if success:
            print("Welcome email sent successfully")
            
    Error Handling:
        - Returns False if user has no email address
        - Logs errors and returns False if email sending fails
        - Graceful degradation (app continues working without emails)
    """
    # Check if user has email address
    if not user.email:
        return False
    
    try:
        # Prepare email content
        subject = 'Welcome to JWT Auth App'
        message = f'''
        Hello {user.first_name or user.username},
        
        Welcome to our JWT Authentication application!
        
        Your account has been successfully created.
        
        Best regards,
        JWT Auth Team
        '''
        
        # Uncomment to actually send emails (requires email configuration)
        # send_mail(
        #     subject,
        #     message,
        #     settings.DEFAULT_FROM_EMAIL,
        #     [user.email],
        #     fail_silently=False,
        # )
        
        # Log email sending attempt
        logger.info(f"Welcome email would be sent to: {user.email}")
        return True
        
    except Exception as e:
        # Log error and return False
        logger.error(f"Error sending welcome email to {user.email}: {str(e)}")
        return False

def validate_password_strength(password):
    """
    Validate password strength against security requirements.
    
    This function checks if a password meets the minimum security
    requirements for the application. It returns a list of validation
    errors that can be displayed to users.
    
    Args:
        password (str): Password string to validate
        
    Returns:
        list: List of error messages (empty if password is valid)
        
    Requirements:
        - Minimum 8 characters length
        - At least one digit (0-9)
        - At least one uppercase letter (A-Z)
        - At least one lowercase letter (a-z)
        
    Example:
        errors = validate_password_strength("weak")
        # Returns: [
        #     "Password must be at least 8 characters long",
        #     "Password must contain at least one digit",
        #     "Password must contain at least one uppercase letter"
        # ]
        
        errors = validate_password_strength("StrongPass123")
        # Returns: [] (empty list - password is valid)
        
    Usage:
        - Form validation
        - API validation
        - Password change validation
        - Registration validation
    """
    errors = []
    
    # Check minimum length requirement
    if len(password) < 8:
        errors.append("Password must be at least 8 characters long")
    
    # Check for at least one digit
    if not any(char.isdigit() for char in password):
        errors.append("Password must contain at least one digit")
    
    # Check for at least one uppercase letter
    if not any(char.isupper() for char in password):
        errors.append("Password must contain at least one uppercase letter")
    
    # Check for at least one lowercase letter
    if not any(char.islower() for char in password):
        errors.append("Password must contain at least one lowercase letter")
    
    return errors

def get_user_profile_completion(user):
    """
    Calculate user profile completion percentage.
    
    This function analyzes a user's profile data and calculates what
    percentage of the profile fields have been completed. It's used
    for encouraging users to complete their profiles.
    
    Args:
        user (User): Django User instance to analyze
        
    Returns:
        int: Completion percentage (0-100)
        
    Fields Considered:
        - username (always present, required for account creation)
        - email (optional but recommended)
        - first_name (optional)
        - last_name (optional)
        - bio (from profile, optional)
        - phone (from profile, optional)
        
    Calculation:
        - Total possible fields: 6
        - Completed fields: Count of non-empty fields
        - Percentage: (completed / total) * 100
        
    Example:
        completion = get_user_profile_completion(user)
        # Returns: 83 (if 5 out of 6 fields are completed)
        
    Usage:
        - Profile completion indicators
        - User onboarding progress
        - API response enhancement
        - Dashboard statistics
        
    Note:
        Returns 0 if user has no profile (shouldn't happen due to signals)
    """
    # Check if user has a profile
    if not hasattr(user, 'auth_profile'):
        return 0
    
    profile = user.auth_profile
    total_fields = 6  # username, email, first_name, last_name, bio, phone
    completed_fields = 0
    
    # Count completed fields
    if user.username:  # Should always be present
        completed_fields += 1
    if user.email:
        completed_fields += 1
    if user.first_name:
        completed_fields += 1
    if user.last_name:
        completed_fields += 1
    if profile.bio:
        completed_fields += 1
    if profile.phone:
        completed_fields += 1
    
    # Calculate and return percentage
    return int((completed_fields / total_fields) * 100)

def is_profile_complete(user):
    """
    Check if user profile is sufficiently complete.
    
    This function determines if a user's profile has enough information
    to be considered "complete" for application purposes. It uses a
    threshold-based approach.
    
    Args:
        user (User): Django User instance to check
        
    Returns:
        bool: True if profile is complete, False otherwise
        
    Threshold:
        - Profile is considered complete if >= 80% of fields are filled
        - This means at least 5 out of 6 fields must be completed
        
    Example:
        if is_profile_complete(user):
            print("Profile is complete!")
        else:
            print("Please complete your profile")
            
    Usage:
        - Profile verification triggers
        - Access control decisions
        - User experience customization
        - Onboarding flow control
        
    Related:
        - Uses get_user_profile_completion() internally
        - Threshold can be adjusted by modifying the comparison value
    """
    return get_user_profile_completion(user) >= 80

def get_user_display_name(user):
    """
    Get user's preferred display name for UI presentation.
    
    This function returns the most appropriate display name for a user
    based on available information, with a fallback hierarchy for
    better user experience.
    
    Args:
        user (User): Django User instance
        
    Returns:
        str: User's display name
        
    Display Name Priority:
        1. Full name (first + last name) if both are available
        2. First name only if available
        3. Username as fallback (always available)
        
    Examples:
        # User with full name
        get_user_display_name(user)  # Returns: "John Doe"
        
        # User with first name only
        get_user_display_name(user)  # Returns: "John"
        
        # User with username only
        get_user_display_name(user)  # Returns: "johndoe123"
        
    Usage:
        - UI display in templates
        - Email personalization
        - Welcome messages
        - User identification in logs
        - API response formatting
        
    Note:
        Always returns a non-empty string since username is required
    """
    # Check for full name (first + last)
    if user.first_name and user.last_name:
        return f"{user.first_name} {user.last_name}"
    # Check for first name only
    elif user.first_name:
        return user.first_name
    # Fallback to username
    else:
        return user.username

class UserActivityLogger:
    """
    Utility class for centralized user activity logging.
    
    This class provides static methods for logging various user activities
    throughout the application. It helps with security monitoring, debugging,
    and user behavior analysis.
    
    Features:
        - Centralized logging interface
        - IP address tracking when available
        - Consistent log message formatting
        - Security event monitoring
        - User behavior tracking
        
    Log Levels:
        - Uses INFO level for normal activities
        - Can be extended for WARNING/ERROR levels for security events
        
    Usage:
        UserActivityLogger.log_login(user, request)
        UserActivityLogger.log_registration(user, request)
        
    Security Benefits:
        - Track login attempts and patterns
        - Monitor registration activity
        - Audit profile changes
        - IP address logging for security analysis
    """
    
    @staticmethod
    def log_login(user, request=None):
        """
        Log user login activity with IP address tracking.
        
        Args:
            user (User): User who logged in
            request (HttpRequest, optional): HTTP request object for IP tracking
            
        Logs:
            - Username
            - IP address (if request provided)
            - Timestamp (automatic via logging)
            
        Example Log:
            "User testuser logged in from IP: 192.168.1.100"
        """
        ip_address = None
        if request:
            # Extract IP address from request headers
            ip_address = request.META.get('REMOTE_ADDR')
        
        logger.info(f"User {user.username} logged in from IP: {ip_address}")
    
    @staticmethod
    def log_logout(user, request=None):
        """
        Log user logout activity with IP address tracking.
        
        Args:
            user (User): User who logged out
            request (HttpRequest, optional): HTTP request object for IP tracking
            
        Logs:
            - Username
            - IP address (if request provided)
            - Timestamp (automatic via logging)
            
        Example Log:
            "User testuser logged out from IP: 192.168.1.100"
        """
        ip_address = None
        if request:
            # Extract IP address from request headers
            ip_address = request.META.get('REMOTE_ADDR')
        
        logger.info(f"User {user.username} logged out from IP: {ip_address}")
    
    @staticmethod
    def log_registration(user, request=None):
        """
        Log new user registration activity with IP address tracking.
        
        Args:
            user (User): Newly registered user
            request (HttpRequest, optional): HTTP request object for IP tracking
            
        Logs:
            - Username
            - IP address (if request provided)
            - Timestamp (automatic via logging)
            
        Example Log:
            "New user testuser registered from IP: 192.168.1.100"
            
        Security Note:
            Registration logging helps detect spam or automated registration attempts
        """
        ip_address = None
        if request:
            # Extract IP address from request headers
            ip_address = request.META.get('REMOTE_ADDR')
        
        logger.info(f"New user {user.username} registered from IP: {ip_address}")
    
    @staticmethod
    def log_profile_update(user, request=None):
        """
        Log user profile update activity.
        
        Args:
            user (User): User who updated their profile
            request (HttpRequest, optional): HTTP request object (for future use)
            
        Logs:
            - Username
            - Timestamp (automatic via logging)
            
        Example Log:
            "User testuser updated their profile"
            
        Note:
            Currently doesn't log IP address, but request parameter is available
            for future enhancement if needed
        """
        logger.info(f"User {user.username} updated their profile")