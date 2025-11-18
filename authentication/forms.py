"""
Authentication Forms Module

This module contains Django forms for the web interface of the JWT authentication system.
Forms handle HTML form rendering, validation, and data processing for web pages.

Forms:
- CustomUserCreationForm: Enhanced user registration form with additional fields
- UserProfileForm: Form for editing user profile information
- LoginForm: Simple login form for web authentication

Features:
- HTML form rendering with proper widgets
- Server-side validation
- Custom field configurations
- Integration with Django's authentication system
- User-friendly error messages
"""

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import UserProfile

class CustomUserCreationForm(UserCreationForm):
    """
    Enhanced user registration form with additional fields.
    
    This form extends Django's built-in UserCreationForm to include
    additional fields like email, first name, and last name. It provides
    a comprehensive registration experience for web users.
    
    Fields:
        username: Unique username (inherited from UserCreationForm)
        email: Email address (required)
        first_name: User's first name (optional)
        last_name: User's last name (optional)
        password1: Password (inherited from UserCreationForm)
        password2: Password confirmation (inherited from UserCreationForm)
        
    Features:
        - Email field validation
        - Optional name fields
        - Password strength validation (via Django validators)
        - Password confirmation validation
        - Automatic user creation with additional fields
        
    Validation:
        - Inherits username and password validation from UserCreationForm
        - Email format validation
        - Password matching validation
    """
    
    # Additional email field (required)
    email = forms.EmailField(required=True)
    
    # Optional name fields
    first_name = forms.CharField(max_length=30, required=False)
    last_name = forms.CharField(max_length=30, required=False)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')
    
    def save(self, commit=True):
        """
        Save the user with additional field data.
        
        Args:
            commit: Whether to save to database immediately
            
        Returns:
            User: Created user instance
            
        Process:
            1. Call parent save() method with commit=False
            2. Add additional field data to user instance
            3. Save to database if commit=True
        """
        # Get user instance from parent form (not yet saved)
        user = super().save(commit=False)
        
        # Add additional field data
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        
        # Save to database if requested
        if commit:
            user.save()
        return user

class UserProfileForm(forms.ModelForm):
    """
    Form for editing user profile information.
    
    This form allows users to update their profile information including
    biography and phone number. It provides custom widgets for better
    user experience and includes field validation.
    
    Fields:
        bio: User's biography/description (textarea widget)
        phone: Phone number with international format validation
        
    Features:
        - Custom textarea widget for bio with placeholder
        - Custom text input widget for phone with placeholder
        - Automatic validation via model validators
        - User-friendly field presentation
        
    Validation:
        - Bio length validation (max 500 characters via model)
        - Phone number format validation (international format)
        - Field-level validation inherited from model
        
    Widgets:
        - Bio: Textarea with 3 rows and helpful placeholder
        - Phone: Text input with placeholder text
    """
    
    class Meta:
        model = UserProfile
        fields = ('bio', 'phone')
        
        # Custom widgets for better user experience
        widgets = {
            'bio': forms.Textarea(attrs={
                'rows': 3, 
                'placeholder': 'Tell us about yourself...'
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': 'Your phone number'
            })
        }

class LoginForm(forms.Form):
    """
    Simple login form for web authentication.
    
    This form provides a clean interface for user login with username
    and password fields. It's used by the web interface login page.
    
    Fields:
        username: User's username (max 150 characters)
        password: User's password (password input widget)
        
    Features:
        - Username field with appropriate length limit
        - Password field with hidden input (PasswordInput widget)
        - Simple validation for required fields
        - Clean form presentation
        
    Usage:
        - Web login page
        - Form validation before authentication
        - HTML form rendering
        
    Note:
        This form only handles field validation and rendering.
        Actual authentication is performed in the view using
        Django's authenticate() function.
    """
    
    # Username field with maximum length matching Django's User model
    username = forms.CharField(max_length=150)
    
    # Password field with hidden input widget
    password = forms.CharField(widget=forms.PasswordInput)