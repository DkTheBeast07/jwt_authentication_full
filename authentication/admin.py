"""
Authentication Admin Module

This module configures the Django admin interface for the JWT authentication system.
It provides enhanced admin interfaces for User and UserProfile models with
custom functionality and improved user experience.

Admin Classes:
- UserProfileInline: Inline editing of UserProfile within User admin
- UserAdmin: Enhanced User admin with profile integration
- UserProfileAdmin: Dedicated admin interface for UserProfile management

Features:
- Inline profile editing within user admin
- Custom list displays with profile information
- Search and filtering capabilities
- Organized fieldsets for better UX
- Profile verification status display
- Timestamp tracking
- Read-only fields for system-managed data
"""

from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import UserProfile

class UserProfileInline(admin.StackedInline):
    """
    Inline admin interface for UserProfile within User admin.
    
    This class allows editing UserProfile information directly within
    the User admin page, providing a seamless editing experience.
    
    Configuration:
        model: UserProfile model to inline
        can_delete: False (profiles shouldn't be deleted separately)
        verbose_name_plural: Display name in admin interface
        fields: Specific fields to show in inline form
        
    Features:
        - Stacked layout for better field organization
        - Profile cannot be deleted (maintains data integrity)
        - Shows essential profile fields only
        - Integrated with User editing workflow
        
    Fields Displayed:
        - bio: User's biography/description
        - phone: Phone number with validation
        - avatar: Avatar URL
        - is_verified: Verification status (can be manually set by admin)
        
    Usage:
        Automatically included in the enhanced UserAdmin interface
    """
    model = UserProfile
    can_delete = False  # Prevent profile deletion from user admin
    verbose_name_plural = 'Profile'
    fields = ('bio', 'phone', 'avatar', 'is_verified')

class UserAdmin(BaseUserAdmin):
    """
    Enhanced User admin interface with integrated profile management.
    
    This class extends Django's default UserAdmin to include profile
    information and provide better user management capabilities.
    
    Features:
        - Inline profile editing
        - Profile status display in list view
        - Enhanced list display with profile information
        - Custom filtering options
        - Profile verification status indicator
        
    Enhancements over BaseUserAdmin:
        - Adds UserProfileInline for profile editing
        - Shows profile verification status in user list
        - Maintains all original UserAdmin functionality
        
    List Display:
        - username: User's unique identifier
        - email: User's email address
        - first_name: User's first name
        - last_name: User's last name
        - is_staff: Staff status indicator
        - date_joined: Account creation date
        - get_profile_status: Custom profile verification status
        
    Filtering:
        - Staff status
        - Superuser status
        - Active status
        - Registration date
    """
    # Include profile inline for integrated editing
    inlines = (UserProfileInline,)
    
    # Enhanced list display with profile information
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'date_joined', 'get_profile_status')
    
    # Filtering options for user management
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'date_joined')
    
    def get_profile_status(self, obj):
        """
        Get and display profile verification status.
        
        This method provides a human-readable profile status for the
        admin list view, helping administrators quickly identify
        profile completion status.
        
        Args:
            obj: User instance
            
        Returns:
            str: Profile status description
            
        Status Options:
            - 'Verified': Profile is complete and verified
            - 'Not Verified': Profile exists but not verified
            - 'No Profile': Profile doesn't exist (shouldn't happen due to signals)
            
        Error Handling:
            - Returns 'No Profile' if profile access fails
            - Graceful handling of missing profiles
        """
        try:
            return 'Verified' if obj.auth_profile.is_verified else 'Not Verified'
        except:
            return 'No Profile'
    
    # Set column header for the custom method
    get_profile_status.short_description = 'Profile Status'

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """
    Dedicated admin interface for UserProfile model management.
    
    This class provides a comprehensive admin interface for managing
    user profiles independently of the User model, with advanced
    filtering, searching, and organization features.
    
    Features:
        - Comprehensive list display with key information
        - Advanced filtering by verification status and dates
        - Search across user and profile fields
        - Organized fieldsets for better UX
        - Read-only timestamp fields
        - Collapsible sections for optional information
        
    List Display:
        - user: Associated user (clickable link)
        - phone: User's phone number
        - is_verified: Verification status
        - created_at: Profile creation timestamp
        - updated_at: Last modification timestamp
        
    Filtering Options:
        - Verification status (verified/not verified)
        - Creation date range
        - Update date range
        
    Search Capabilities:
        - Username search
        - Email search
        - Phone number search
        
    Fieldset Organization:
        - User Information: Associated user
        - Profile Details: Editable profile fields
        - Timestamps: System-managed dates (collapsible)
    """
    
    # List view configuration
    list_display = ('user', 'phone', 'is_verified', 'created_at', 'updated_at')
    list_filter = ('is_verified', 'created_at', 'updated_at')
    search_fields = ('user__username', 'user__email', 'phone')
    
    # Read-only fields (system-managed)
    readonly_fields = ('created_at', 'updated_at')
    
    # Organized fieldsets for better user experience
    fieldsets = (
        ('User Information', {
            'fields': ('user',),
            'description': 'The user account associated with this profile.'
        }),
        ('Profile Details', {
            'fields': ('bio', 'phone', 'avatar', 'is_verified'),
            'description': 'User profile information and verification status.'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
            'description': 'System-managed timestamps for audit purposes.'
        })
    )

# Re-register User admin with enhanced functionality
# This replaces Django's default UserAdmin with our enhanced version
admin.site.unregister(User)  # Remove default User admin
admin.site.register(User, UserAdmin)  # Register our enhanced User admin
