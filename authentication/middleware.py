"""
Authentication Middleware Module

This module contains custom middleware classes for the JWT authentication system.
Middleware components process requests and responses globally across the application.

Middleware Classes:
- RequestLoggingMiddleware: Logs all incoming requests with user and IP information
- SecurityHeadersMiddleware: Adds security headers to all responses

Features:
- Request logging for monitoring and debugging
- Security header injection for protection
- IP address extraction and logging
- User activity tracking
- Global request/response processing

Security Benefits:
- Enhanced monitoring capabilities
- Security header protection
- Request tracking and auditing
- IP-based activity logging
"""

import logging
from django.utils.deprecation import MiddlewareMixin
from django.contrib.auth.models import AnonymousUser

# Initialize logger for middleware operations
logger = logging.getLogger(__name__)

class RequestLoggingMiddleware(MiddlewareMixin):
    """
    Middleware for logging all incoming requests with user and IP information.
    
    This middleware logs every request to the application, including the HTTP method,
    path, authenticated user, and client IP address. It's useful for monitoring,
    debugging, and security analysis.
    
    Features:
        - Logs all HTTP requests
        - Captures user information (authenticated or anonymous)
        - Extracts and logs client IP addresses
        - Handles proxy forwarded IPs
        - Provides comprehensive request tracking
        
    Log Format:
        "Request: GET /api/auth/login/ - User: testuser - IP: 192.168.1.100"
        
    Use Cases:
        - Security monitoring
        - User activity tracking
        - Debugging request issues
        - Performance analysis
        - Audit trail creation
        
    Configuration:
        Add to MIDDLEWARE in settings.py:
        'authentication.middleware.RequestLoggingMiddleware'
    """
    
    def process_request(self, request):
        """
        Process incoming request and log details.
        
        Args:
            request: Django HttpRequest object
            
        Logging Information:
            - HTTP method (GET, POST, PUT, etc.)
            - Request path/URL
            - Username (if authenticated) or 'Anonymous'
            - Client IP address
            
        Process:
            1. Extract user information from request
            2. Determine username (authenticated or anonymous)
            3. Get client IP address (handling proxies)
            4. Log request details
        """
        # Get user from request (may be AnonymousUser)
        user = getattr(request, 'user', AnonymousUser())
        # Determine username for logging
        username = user.username if user.is_authenticated else 'Anonymous'
        
        # Log request with comprehensive information
        logger.info(f"Request: {request.method} {request.path} - User: {username} - IP: {self.get_client_ip(request)}")
    
    def get_client_ip(self, request):
        """
        Extract client IP address from request, handling proxy forwarding.
        
        Args:
            request: Django HttpRequest object
            
        Returns:
            str: Client IP address
            
        IP Extraction Logic:
            1. Check X-Forwarded-For header (proxy/load balancer)
            2. Use first IP if multiple IPs in header
            3. Fall back to REMOTE_ADDR if no forwarded header
            
        Proxy Handling:
            - X-Forwarded-For header contains original client IP
            - Multiple IPs separated by commas (client, proxy1, proxy2)
            - First IP is the original client
            
        Security Note:
            X-Forwarded-For can be spoofed, but useful for logging
        """
        # Check for forwarded IP (from proxy/load balancer)
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            # Take first IP from comma-separated list
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            # Use direct connection IP
            ip = request.META.get('REMOTE_ADDR')
        return ip

class SecurityHeadersMiddleware(MiddlewareMixin):
    """
    Middleware for adding security headers to all HTTP responses.
    
    This middleware automatically adds security-related HTTP headers to every
    response, providing protection against various web vulnerabilities and attacks.
    
    Security Headers Added:
        - X-Content-Type-Options: Prevents MIME type sniffing
        - X-Frame-Options: Prevents clickjacking attacks
        - X-XSS-Protection: Enables XSS filtering in browsers
        - Referrer-Policy: Controls referrer information leakage
        
    Security Benefits:
        - Prevents MIME type confusion attacks
        - Blocks clickjacking attempts
        - Enables browser XSS protection
        - Controls referrer information sharing
        - Enhances overall application security
        
    Configuration:
        Add to MIDDLEWARE in settings.py:
        'authentication.middleware.SecurityHeadersMiddleware'
        
    Note:
        Should be placed early in middleware stack for maximum coverage
    """
    
    def process_response(self, request, response):
        """
        Add security headers to HTTP response.
        
        Args:
            request: Django HttpRequest object
            response: Django HttpResponse object
            
        Returns:
            HttpResponse: Response with added security headers
            
        Headers Added:
            X-Content-Type-Options: nosniff
                - Prevents browsers from MIME-sniffing responses
                - Reduces risk of MIME type confusion attacks
                
            X-Frame-Options: DENY
                - Prevents page from being displayed in frames/iframes
                - Protects against clickjacking attacks
                
            X-XSS-Protection: 1; mode=block
                - Enables browser's built-in XSS filtering
                - Blocks pages when XSS attacks detected
                
            Referrer-Policy: strict-origin-when-cross-origin
                - Controls referrer information sent with requests
                - Balances functionality with privacy protection
        """
        # Prevent MIME type sniffing
        response['X-Content-Type-Options'] = 'nosniff'
        
        # Prevent clickjacking attacks
        response['X-Frame-Options'] = 'DENY'
        
        # Enable XSS protection in browsers
        response['X-XSS-Protection'] = '1; mode=block'
        
        # Control referrer information leakage
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        return response