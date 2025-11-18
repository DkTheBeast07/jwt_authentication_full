"""
Authentication Validators Module

This module contains custom validation functions and classes for the JWT authentication system.
Validators ensure data integrity and security by enforcing specific requirements.

Validators:
- CustomPasswordValidator: Comprehensive password strength validation
- validate_phone_number: Phone number format validation

Features:
- Password strength requirements (length, complexity, uniqueness)
- International phone number format validation
- User-friendly error messages
- Integration with Django's validation system
- Security-focused validation rules
"""

import re
from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _

class CustomPasswordValidator:
    """
    Custom password validator with comprehensive security requirements.
    
    This validator enforces strong password policies to enhance security
    by requiring multiple character types and preventing common weaknesses.
    
    Requirements:
        - Minimum 8 characters length
        - At least one uppercase letter (A-Z)
        - At least one lowercase letter (a-z)
        - At least one digit (0-9)
        - At least one special character
        - Cannot contain username
    """
    
    def validate(self, password, user=None):
        """
        Validate password against security requirements.
        
        Args:
            password (str): Password to validate
            user (User, optional): User instance for username checking
            
        Raises:
            ValidationError: If password doesn't meet requirements
        """
        errors = []
        
        if len(password) < 8:
            errors.append(_("Password must be at least 8 characters long."))
        
        if not re.search(r'[A-Z]', password):
            errors.append(_("Password must contain at least one uppercase letter."))
        
        if not re.search(r'[a-z]', password):
            errors.append(_("Password must contain at least one lowercase letter."))
        
        if not re.search(r'\d', password):
            errors.append(_("Password must contain at least one digit."))
        
        if not re.search(r'[!@#$%^&*(),.?\":{}|<>]', password):
            errors.append(_("Password must contain at least one special character."))
        
        if user and user.username and user.username.lower() in password.lower():
            errors.append(_("Password cannot contain the username."))
        
        if errors:
            raise ValidationError(errors)
    
    def get_help_text(self):
        """
        Get help text describing password requirements.
        
        Returns:
            str: Human-readable description of password requirements
        """
        return _(
            "Your password must contain at least 8 characters, including uppercase, "
            "lowercase, digit, and special character."
        )

def validate_phone_number(value):
    """
    Validate phone number format for international compatibility.
    
    This function validates phone numbers against international standards,
    ensuring they follow the correct format for global compatibility.
    
    Args:
        value (str): Phone number string to validate
        
    Raises:
        ValidationError: If phone number format is invalid
        
    Format Requirements:
        - Optional '+' prefix for international format
        - Optional '1' for North American numbers
        - 9-15 digits total (international standard)
        - No spaces, dashes, or other characters
        
    Valid Examples:
        - +1234567890
        - 1234567890
        - +447123456789
    """
    phone_regex = re.compile(r'^\+?1?\d{9,15}$')
    if not phone_regex.match(value):
        raise ValidationError(
            _('Phone number must be entered in the format: "+999999999". Up to 15 digits allowed.')
        )