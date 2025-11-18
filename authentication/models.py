"""
Authentication Models Module

This module defines the database models for the JWT authentication system.
It extends Django's built-in User model with additional profile information
and provides custom validation for user data.

Models:
- UserProfile: Extended user information including bio, phone, avatar, and verification status

Features:
- Automatic profile creation via Django signals
- Custom field validation (phone number format)
- Timestamped records for audit trails
- Admin-friendly model configuration
- Proper string representations for debugging
"""

from django.db import models
from django.contrib.auth.models import User
from .validators import validate_phone_number


class UserProfile(models.Model):
    """
    Extended user profile model for storing additional user information.
    
    This model extends Django's built-in User model with additional fields
    for storing profile information like bio, phone number, avatar, and
    verification status. It's automatically created when a User is created
    via Django signals.
    
    Attributes:
        user: Link to Django User model (OneToOneField)
        bio: User's biography/description (max 500 chars)
        phone: Phone number with international format validation
        avatar: URL to user's avatar image
        is_verified: Whether the profile is verified
        created_at: When the profile was created
        updated_at: When the profile was last updated
    """
    
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='auth_profile'
    )
    
    bio = models.TextField(
        max_length=500, 
        blank=True, 
        null=True
    )
    
    phone = models.CharField(
        max_length=15, 
        blank=True, 
        null=True, 
        validators=[validate_phone_number]
    )
    
    avatar = models.CharField(
        max_length=200, 
        blank=True, 
        null=True
    )
    
    is_verified = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """
        Return string representation of the profile.
        
        Returns:
            str: Human-readable string showing profile ownership
        """
        return f"Profile of {self.user.username}"

    class Meta:
        """
        Model metadata configuration for ordering and admin display.
        """
        ordering = ['-created_at']
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
