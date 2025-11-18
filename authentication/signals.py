"""
Authentication Signals Module

This module contains Django signal handlers for the JWT authentication system.
Signals provide automatic responses to model events like creation, updates, and deletion.

Signal Handlers:
- create_user_profile: Automatically create UserProfile when User is created
- save_user_profile: Ensure UserProfile is saved when User is saved
- profile_updated: Handle profile update events
- user_pre_delete: Prepare for user deletion
- user_post_delete: Clean up after user deletion
- send_welcome_email: Send welcome email to new users
- profile_completion_check: Auto-verify complete profiles

Features:
- Automatic profile creation and management
- Email notification system
- Profile verification automation
- Activity logging
- Error handling and recovery
- User lifecycle management

Signal Types:
- post_save: Triggered after model save operations
- pre_delete: Triggered before model deletion
- post_delete: Triggered after model deletion
"""

from django.db.models.signals import post_save, pre_delete, post_delete
from django.dispatch import receiver
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from .models import UserProfile
import logging

# Initialize logger for signal handling
logger = logging.getLogger(__name__)

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Automatically create UserProfile when a new User is created.
    
    This signal handler ensures that every User has an associated UserProfile.
    It's triggered immediately after a User instance is saved to the database
    for the first time.
    
    Args:
        sender: The model class (User) that sent the signal
        instance: The actual User instance that was saved
        created: Boolean indicating if this is a new instance
        **kwargs: Additional keyword arguments from the signal
        
    Process:
        1. Check if this is a new User creation (created=True)
        2. Create associated UserProfile instance
        3. Log successful creation
        4. Handle any errors gracefully
        
    Error Handling:
        - Logs errors if profile creation fails
        - Doesn't raise exceptions to avoid breaking user creation
        - Allows manual profile creation later if needed
        
    Example:
        When User.objects.create_user() is called, this signal automatically
        creates the corresponding UserProfile instance.
        
    Related:
        - Works with save_user_profile signal for profile management
        - Triggered by user registration in views
        - Essential for profile-dependent functionality
    """
    if created:
        try:
            # Create new UserProfile for the new user
            UserProfile.objects.create(user=instance)
            logger.info(f"Profile created for user: {instance.username}")
        except Exception as e:
            # Log error but don't raise exception to avoid breaking user creation
            logger.error(f"Error creating profile for user {instance.username}: {str(e)}")

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """
    Ensure UserProfile is saved when User is saved and handle missing profiles.
    
    This signal handler maintains the integrity of the User-UserProfile
    relationship by ensuring profiles exist and are kept in sync.
    
    Args:
        sender: The model class (User) that sent the signal
        instance: The User instance that was saved
        **kwargs: Additional keyword arguments from the signal
        
    Process:
        1. Check if user has an associated profile
        2. Save existing profile to trigger any profile-level signals
        3. Create profile if it doesn't exist (fallback mechanism)
        4. Handle errors gracefully
        
    Fallback Mechanism:
        - If a User somehow exists without a profile, this creates one
        - Provides redundancy with create_user_profile signal
        - Ensures profile availability for all users
        
    Error Handling:
        - Logs errors without raising exceptions
        - Maintains application stability
        - Allows manual intervention if needed
        
    Use Cases:
        - User information updates
        - Admin panel user modifications
        - Programmatic user updates
        - Profile recovery scenarios
    """
    try:
        if hasattr(instance, 'auth_profile'):
            # Save existing profile (triggers profile signals)
            instance.auth_profile.save()
        else:
            # Create profile if it doesn't exist (fallback mechanism)
            UserProfile.objects.get_or_create(user=instance)
    except Exception as e:
        # Log error but don't raise exception
        logger.error(f"Error saving profile for user {instance.username}: {str(e)}")

@receiver(post_save, sender=UserProfile)
def profile_updated(sender, instance, created, **kwargs):
    """
    Handle UserProfile update events for logging and monitoring.
    
    This signal handler logs profile updates for audit trails and
    monitoring purposes. It only logs actual updates, not new creations.
    
    Args:
        sender: The model class (UserProfile) that sent the signal
        instance: The UserProfile instance that was saved
        created: Boolean indicating if this is a new instance
        **kwargs: Additional keyword arguments from the signal
        
    Process:
        1. Check if this is an update (not creation)
        2. Log the profile update event
        3. Include username for identification
        
    Logging Benefits:
        - Audit trail for profile changes
        - User activity monitoring
        - Security event tracking
        - Debugging assistance
        
    Example Log:
        "Profile updated for user: testuser"
        
    Related:
        - Works with profile_completion_check signal
        - Triggered by profile edit forms
        - Used by UserActivityLogger in views
    """
    if not created:
        # Log profile update (not creation)
        logger.info(f"Profile updated for user: {instance.user.username}")

@receiver(pre_delete, sender=User)
def user_pre_delete(sender, instance, **kwargs):
    """
    Handle preparation tasks before User deletion.
    
    This signal handler performs any necessary cleanup or logging
    before a User instance is deleted from the database.
    
    Args:
        sender: The model class (User) that sent the signal
        instance: The User instance about to be deleted
        **kwargs: Additional keyword arguments from the signal
        
    Process:
        1. Log the impending user deletion
        2. Perform any necessary cleanup tasks
        3. Prepare for cascading deletions
        
    Use Cases:
        - Audit logging for user deletions
        - Cleanup of external resources
        - Notification of related systems
        - Security event logging
        
    Example Log:
        "Preparing to delete user: testuser"
        
    Note:
        - UserProfile will be automatically deleted due to CASCADE relationship
        - This signal runs before the actual deletion occurs
        - Can be extended for additional cleanup tasks
    """
    # Log user deletion preparation
    logger.info(f"Preparing to delete user: {instance.username}")

@receiver(post_delete, sender=User)
def user_post_delete(sender, instance, **kwargs):
    """
    Handle cleanup tasks after User deletion.
    
    This signal handler performs final cleanup and logging after
    a User instance has been successfully deleted from the database.
    
    Args:
        sender: The model class (User) that sent the signal
        instance: The User instance that was deleted
        **kwargs: Additional keyword arguments from the signal
        
    Process:
        1. Log successful user deletion
        2. Perform any final cleanup tasks
        3. Update related systems if needed
        
    Use Cases:
        - Audit logging for completed deletions
        - Final cleanup of external resources
        - Notification of related systems
        - Security event completion logging
        
    Example Log:
        "User deleted: testuser"
        
    Note:
        - Associated UserProfile is already deleted due to CASCADE
        - This signal runs after successful deletion
        - Can be extended for additional cleanup tasks
    """
    # Log successful user deletion
    logger.info(f"User deleted: {instance.username}")

# Email notification signals (optional - requires email configuration)
@receiver(post_save, sender=User)
def send_welcome_email(sender, instance, created, **kwargs):
    """
    Send welcome email to newly registered users.
    
    This signal handler automatically sends a welcome email to new users
    when they register. It only sends emails to users with valid email addresses.
    
    Args:
        sender: The model class (User) that sent the signal
        instance: The User instance that was created
        created: Boolean indicating if this is a new instance
        **kwargs: Additional keyword arguments from the signal
        
    Process:
        1. Check if this is a new user creation
        2. Verify user has an email address
        3. Send welcome email with personalized content
        4. Log email sending attempt
        5. Handle errors gracefully
        
    Email Configuration:
        - Requires EMAIL_BACKEND setting in Django settings
        - Requires DEFAULT_FROM_EMAIL setting
        - Currently disabled by default (see commented send_mail call)
        
    To Enable:
        Uncomment the send_mail() call and ensure email settings are configured
        
    Error Handling:
        - Logs errors without raising exceptions
        - Uses fail_silently=True to prevent registration failures
        - Graceful degradation if email service is unavailable
        
    Example Log:
        "Welcome email would be sent to: user@example.com"
    """
    if created and instance.email:
        try:
            # Uncomment and configure if you want to send welcome emails
            # send_mail(
            #     'Welcome to JWT Auth App',
            #     f'Hello {instance.username}, welcome to our application!',
            #     settings.DEFAULT_FROM_EMAIL,
            #     [instance.email],
            #     fail_silently=True,
            # )
            logger.info(f"Welcome email would be sent to: {instance.email}")
        except Exception as e:
            logger.error(f"Error sending welcome email to {instance.email}: {str(e)}")

@receiver(post_save, sender=UserProfile)
def profile_completion_check(sender, instance, **kwargs):
    """
    Automatically verify profiles when they become complete.
    
    This signal handler checks if a user's profile has sufficient information
    and automatically marks it as verified. This encourages users to complete
    their profiles and enables profile-dependent features.
    
    Args:
        sender: The model class (UserProfile) that sent the signal
        instance: The UserProfile instance that was saved
        **kwargs: Additional keyword arguments from the signal
        
    Verification Criteria:
        - Profile must have bio text
        - Profile must have phone number
        - User must have email address
        - Profile must not already be verified
        
    Process:
        1. Check if all required fields are present
        2. Check if profile is not already verified
        3. Mark profile as verified
        4. Save only the is_verified field to avoid recursion
        5. Log the verification event
        
    Benefits:
        - Automatic profile verification
        - Encourages profile completion
        - Enables profile-dependent features
        - Reduces manual verification overhead
        
    Recursion Prevention:
        - Uses update_fields=['is_verified'] to avoid triggering this signal again
        - Only updates the verification status field
        
    Example Log:
        "Profile marked as verified for user: testuser"
    """
    # Check if profile meets verification criteria
    if instance.bio and instance.phone and instance.user.email:
        if not instance.is_verified:
            # Mark profile as verified
            instance.is_verified = True
            # Save only the verification field to avoid signal recursion
            instance.save(update_fields=['is_verified'])
            logger.info(f"Profile marked as verified for user: {instance.user.username}")