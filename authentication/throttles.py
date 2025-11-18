"""
Authentication Throttles Module

This module contains custom throttle classes for rate limiting in the JWT authentication system.
Throttles prevent abuse by limiting the number of requests per time period.

Throttle Classes:
- LoginRateThrottle: Limits login attempts to prevent brute force attacks
- RegisterRateThrottle: Limits registration attempts to prevent spam
- PasswordChangeRateThrottle: Limits password change attempts for security

Features:
- IP-based rate limiting for anonymous users
- User-based rate limiting for authenticated users
- Configurable time windows and limits
- Integration with DRF throttling system
- Security-focused rate limiting

Security Benefits:
- Prevents brute force login attacks
- Reduces spam registrations
- Limits password change abuse
- Protects against automated attacks
"""

from rest_framework.throttling import UserRateThrottle, AnonRateThrottle

class LoginRateThrottle(AnonRateThrottle):
    """
    Throttle for login attempts to prevent brute force attacks.
    
    This throttle limits the number of login attempts from a single IP address
    within a specified time window, providing protection against automated
    brute force password attacks.
    
    Inheritance:
        AnonRateThrottle: IP-based throttling for anonymous requests
        
    Configuration:
        - Scope: 'login' (configured in settings.py)
        - Default limit: 5 attempts per minute (configurable)
        - Tracking: By IP address
        
    Security Features:
        - Prevents automated login attempts
        - Slows down brute force attacks
        - Protects user accounts from unauthorized access
        - IP-based tracking works for anonymous requests
        
    Usage:
        Applied automatically in login views via throttle checks
        
    Settings Configuration:
        REST_FRAMEWORK = {
            'DEFAULT_THROTTLE_RATES': {
                'login': '5/min'
            }
        }
    """
    scope = 'login'

class RegisterRateThrottle(AnonRateThrottle):
    """
    Throttle for registration attempts to prevent spam and abuse.
    
    This throttle limits the number of user registration attempts from a
    single IP address, preventing spam account creation and automated abuse.
    
    Inheritance:
        AnonRateThrottle: IP-based throttling for anonymous requests
        
    Configuration:
        - Scope: 'register' (configured in settings.py)
        - Default limit: 3 attempts per minute (configurable)
        - Tracking: By IP address
        
    Security Features:
        - Prevents spam account creation
        - Limits automated registration attempts
        - Reduces server load from abuse
        - Protects against resource exhaustion
        
    Use Cases:
        - Preventing bot registrations
        - Limiting competitor scraping
        - Reducing fake account creation
        - Protecting registration resources
        
    Settings Configuration:
        REST_FRAMEWORK = {
            'DEFAULT_THROTTLE_RATES': {
                'register': '3/min'
            }
        }
    """
    scope = 'register'

class PasswordChangeRateThrottle(UserRateThrottle):
    """
    Throttle for password change attempts to prevent abuse.
    
    This throttle limits the number of password change attempts per user
    within a specified time window, providing security against account
    takeover attempts and password change abuse.
    
    Inheritance:
        UserRateThrottle: User-based throttling for authenticated requests
        
    Configuration:
        - Scope: 'password_change' (configured in settings.py)
        - Default limit: 5 attempts per hour (configurable)
        - Tracking: By authenticated user
        
    Security Features:
        - Prevents password change abuse
        - Limits account takeover attempts
        - Protects against automated attacks on user accounts
        - User-specific tracking for authenticated requests
        
    Use Cases:
        - Preventing rapid password changes
        - Limiting account compromise attempts
        - Protecting user account security
        - Reducing server load from abuse
        
    Settings Configuration:
        REST_FRAMEWORK = {
            'DEFAULT_THROTTLE_RATES': {
                'password_change': '5/hour'
            }
        }
        
    Note:
        Uses UserRateThrottle because password changes require authentication,
        allowing for user-specific rate limiting rather than IP-based.
    """
    scope = 'password_change'