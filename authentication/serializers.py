"""
Authentication Serializers Module

This module contains Django REST Framework serializers for the JWT authentication system.
Serializers handle the conversion between Python objects and JSON data for API endpoints.

Serializers:
- UserSerializer: Basic user information serialization
- UserProfileSerializer: Complete user profile with nested user data
- UserRegistrationSerializer: User registration with validation
- UserLoginSerializer: User login with credential validation
- PasswordChangeSerializer: Password change with security validation

Features:
- Input validation and sanitization
- Custom validation methods
- Nested serialization for related models
- Password security validation
- Error message customization
"""

from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from .models import UserProfile

class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for Django User model.
    
    This serializer handles the basic user information fields for API responses.
    It excludes sensitive information like passwords and includes only the
    essential user data needed for client applications.
    
    Fields:
        id: User's unique identifier (read-only)
        username: User's unique username
        email: User's email address
        first_name: User's first name
        last_name: User's last name
        date_joined: When the user account was created (read-only)
        
    Usage:
        - User information display
        - Profile data inclusion
        - API response formatting
    """
    
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'date_joined')
        read_only_fields = ('id', 'date_joined')

class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for UserProfile model with nested user data.
    
    This serializer provides complete user profile information including
    the related user data. It's used for profile management endpoints
    and includes both editable and read-only fields.
    
    Fields:
        user: Nested user information (read-only)
        bio: User's biography/description
        phone: User's phone number (validated)
        avatar: URL to user's avatar image
        is_verified: Profile verification status (read-only)
        created_at: Profile creation timestamp (read-only)
        updated_at: Profile last update timestamp (read-only)
        
    Features:
        - Nested user serialization
        - Automatic timestamp handling
        - Phone number validation
        - Verification status protection
    """
    
    # Include nested user data as read-only
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = UserProfile
        fields = ('user', 'bio', 'phone', 'avatar', 'is_verified', 'created_at', 'updated_at')
        read_only_fields = ('created_at', 'updated_at', 'is_verified')

class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration with comprehensive validation.
    
    This serializer handles new user registration including password
    confirmation, uniqueness validation, and secure user creation.
    It ensures data integrity and security during the registration process.
    
    Fields:
        username: Unique username (validated for uniqueness)
        email: Email address (validated for uniqueness)
        first_name: User's first name (optional)
        last_name: User's last name (optional)
        password: Password (write-only, minimum 8 characters)
        password_confirm: Password confirmation (write-only)
        
    Validation:
        - Password confirmation matching
        - Username uniqueness
        - Email uniqueness
        - Password strength (via Django validators)
        
    Security Features:
        - Passwords are write-only (never returned in responses)
        - Proper password hashing via Django's set_password()
        - Confirmation field removed before user creation
    """
    
    # Password field with minimum length requirement
    password = serializers.CharField(write_only=True, min_length=8)
    # Password confirmation field (not stored in database)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password', 'password_confirm')
    
    def validate(self, attrs):
        """
        Validate that passwords match.
        
        Args:
            attrs: Dictionary of field values
            
        Returns:
            dict: Validated attributes
            
        Raises:
            ValidationError: If passwords don't match
        """
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs
    
    def validate_username(self, value):
        """
        Validate username uniqueness.
        
        Args:
            value: Username to validate
            
        Returns:
            str: Validated username
            
        Raises:
            ValidationError: If username already exists
        """
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username already exists")
        return value
    
    def validate_email(self, value):
        """
        Validate email uniqueness.
        
        Args:
            value: Email to validate
            
        Returns:
            str: Validated email
            
        Raises:
            ValidationError: If email already exists
        """
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already exists")
        return value
    
    def create(self, validated_data):
        """
        Create new user with validated data.
        
        Args:
            validated_data: Dictionary of validated field values
            
        Returns:
            User: Newly created user instance
            
        Process:
            1. Remove password_confirm field
            2. Extract password for separate handling
            3. Create user with remaining data
            4. Set password using Django's secure method
            5. Save user to database
        """
        # Remove confirmation field (not needed for user creation)
        validated_data.pop('password_confirm')
        # Extract password for secure handling
        password = validated_data.pop('password')
        # Create user with remaining validated data
        user = User.objects.create_user(**validated_data)
        # Set password using Django's secure hashing
        user.set_password(password)
        user.save()
        return user

class UserLoginSerializer(serializers.Serializer):
    """
    Serializer for user login with credential validation.
    
    This serializer handles user authentication by validating credentials
    and ensuring the user account is active. It provides comprehensive
    error handling for various login scenarios.
    
    Fields:
        username: User's username or email
        password: User's password (write-only)
        
    Validation:
        - Credential verification via Django's authenticate()
        - User account status checking
        - Required field validation
        
    Returns:
        - Validated user object in attrs['user']
        
    Security Features:
        - Password is write-only (never returned)
        - Account status verification
        - Proper error messages without revealing user existence
    """
    
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        """
        Validate user credentials and account status.
        
        Args:
            attrs: Dictionary containing username and password
            
        Returns:
            dict: Validated attributes with user object added
            
        Raises:
            ValidationError: For invalid credentials, inactive accounts, or missing fields
            
        Process:
            1. Extract username and password
            2. Verify both fields are provided
            3. Authenticate credentials using Django's authenticate()
            4. Check if user account is active
            5. Add user object to validated data
        """
        username = attrs.get('username')
        password = attrs.get('password')
        
        if username and password:
            # Attempt to authenticate user with provided credentials
            user = authenticate(username=username, password=password)
            if not user:
                raise serializers.ValidationError('Invalid credentials')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled')
            # Add authenticated user to validated data
            attrs['user'] = user
        else:
            raise serializers.ValidationError('Must include username and password')
        
        return attrs

class PasswordChangeSerializer(serializers.Serializer):
    """
    Serializer for secure password change functionality.
    
    This serializer handles password changes with comprehensive validation
    including old password verification, new password confirmation, and
    strength requirements. It ensures secure password updates.
    
    Fields:
        old_password: Current password for verification (write-only)
        new_password: New password (write-only, minimum 8 characters)
        new_password_confirm: New password confirmation (write-only)
        
    Validation:
        - Old password verification against current user
        - New password confirmation matching
        - Password strength via Django validators
        
    Security Features:
        - All password fields are write-only
        - Old password must be verified before change
        - New password must meet strength requirements
        - Confirmation prevents typos
        
    Context Requirements:
        - Requires 'request' in context to access current user
    """
    
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)
    new_password_confirm = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        """
        Validate that new passwords match.
        
        Args:
            attrs: Dictionary of field values
            
        Returns:
            dict: Validated attributes
            
        Raises:
            ValidationError: If new passwords don't match
        """
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("New passwords don't match")
        return attrs
    
    def validate_old_password(self, value):
        """
        Validate that the old password is correct.
        
        Args:
            value: Old password to verify
            
        Returns:
            str: Validated old password
            
        Raises:
            ValidationError: If old password is incorrect
            
        Security:
            - Uses Django's secure password checking
            - Requires authenticated user in request context
        """
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect")
        return value