"""
Authentication Permissions Module

This module contains custom permission classes for the JWT authentication system.
Permissions control access to API endpoints and ensure proper authorization.

Permission Classes:
- IsOwnerOrReadOnly: Allow owners to edit, others to read
- IsProfileOwner: Restrict profile access to owners only
- IsAdminOrReadOnly: Allow admins to edit, authenticated users to read

Features:
- Object-level permissions
- User ownership validation
- Admin privilege checking
- Read/write access control
- Integration with DRF permission system
"""

from rest_framework import permissions

class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission allowing owners to edit objects, others to read.
    
    This permission class implements a common pattern where any authenticated
    user can read (GET, HEAD, OPTIONS) an object, but only the owner can
    modify (POST, PUT, PATCH, DELETE) it.
    
    Permission Logic:
        - Safe methods (GET, HEAD, OPTIONS): Allowed for all authenticated users
        - Unsafe methods (POST, PUT, PATCH, DELETE): Only allowed for object owner
        
    Object Ownership:
        - Determined by comparing obj.user with request.user
        - Assumes objects have a 'user' field indicating ownership
        
    Use Cases:
        - Blog posts (anyone can read, only author can edit)
        - Comments (anyone can read, only commenter can edit)
        - User-generated content with public visibility
        
    Example Usage:
        class MyViewSet(viewsets.ModelViewSet):
            permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]
    """

    def has_object_permission(self, request, view, obj):
        """
        Check if user has permission to access the object.
        
        Args:
            request: HTTP request object
            view: View handling the request
            obj: Object being accessed
            
        Returns:
            bool: True if permission granted, False otherwise
        """
        # Read permissions are allowed for any request,
        # so we'll always allow GET, HEAD or OPTIONS requests.
        if request.method in permissions.SAFE_METHODS:
            return True

        # Write permissions are only allowed to the owner of the object.
        return obj.user == request.user

class IsProfileOwner(permissions.BasePermission):
    """
    Custom permission restricting profile access to owners only.
    
    This permission class ensures users can only access and modify their
    own profile information, providing strict privacy protection.
    
    Permission Logic:
        - View-level: Requires authenticated user
        - Object-level: Only profile owner can access
        
    Security Features:
        - Prevents access to other users' profiles
        - Works with both read and write operations
        - Ensures data privacy and security
        
    Use Cases:
        - User profile management
        - Personal information protection
        - Privacy-sensitive data access
        
    Example Usage:
        class ProfileViewSet(viewsets.ModelViewSet):
            permission_classes = [IsProfileOwner]
    """

    def has_permission(self, request, view):
        """
        Check view-level permission (authentication required).
        
        Args:
            request: HTTP request object
            view: View handling the request
            
        Returns:
            bool: True if user is authenticated, False otherwise
        """
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        """
        Check object-level permission (ownership required).
        
        Args:
            request: HTTP request object
            view: View handling the request
            obj: Profile object being accessed
            
        Returns:
            bool: True if user owns the profile, False otherwise
        """
        return obj.user == request.user

class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Custom permission allowing admins to edit, authenticated users to read.
    
    This permission class implements administrative control where regular
    authenticated users can read data, but only staff members can modify it.
    
    Permission Logic:
        - Safe methods (GET, HEAD, OPTIONS): Requires authentication
        - Unsafe methods (POST, PUT, PATCH, DELETE): Requires staff status
        
    Staff Requirements:
        - User must have is_staff=True for write operations
        - Authentication required for all operations
        
    Use Cases:
        - System configuration data
        - Reference data management
        - Administrative content
        - Moderated user content
        
    Example Usage:
        class SystemConfigViewSet(viewsets.ModelViewSet):
            permission_classes = [IsAdminOrReadOnly]
    """

    def has_permission(self, request, view):
        """
        Check permission based on request method and user status.
        
        Args:
            request: HTTP request object
            view: View handling the request
            
        Returns:
            bool: True if permission granted, False otherwise
            
        Permission Rules:
            - Safe methods: Requires authenticated user
            - Unsafe methods: Requires staff user
        """
        if request.method in permissions.SAFE_METHODS:
            # Read access for authenticated users
            return request.user and request.user.is_authenticated
        # Write access for staff only
        return request.user and request.user.is_staff