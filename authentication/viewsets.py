"""
Authentication ViewSets Module

This module contains Django REST Framework ViewSets for the JWT authentication system.
ViewSets provide a class-based approach to handling API endpoints with automatic
URL routing and full CRUD operations.

ViewSets:
- UserViewSet: Advanced user information management
- UserProfileViewSet: Comprehensive profile management with custom actions

Features:
- Automatic URL routing via DRF router
- Custom actions for specialized functionality
- Proper permission handling
- Activity logging integration
- Profile completion tracking
- Admin-only verification features
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.models import User
from .models import UserProfile
from .serializers import UserSerializer, UserProfileSerializer
from .permissions import IsProfileOwner
from .utils import get_user_profile_completion, UserActivityLogger

class UserViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for advanced user information management.
    
    This ViewSet provides read-only access to user information with
    enhanced features like profile completion tracking. It ensures
    users can only access their own information.
    
    Endpoints Generated:
        - GET /api/v1/users/ - List users (filtered to current user)
        - GET /api/v1/users/{id}/ - Retrieve specific user
        - GET /api/v1/users/me/ - Current user with profile completion
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """
        Filter queryset to show only current user's information.
        
        Returns:
            QuerySet: Filtered to current user only
        """
        # Users can only see their own information
        return User.objects.filter(id=self.request.user.id)
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """
        Get current user information with profile completion.
        
        Returns user data with profile completion percentage.
        
        URL: GET /api/v1/users/me/
        
        Response:
            {
                "id": 1,
                "username": "testuser",
                "email": "test@example.com",
                "profile_completion": 85
            }
        """
        serializer = self.get_serializer(request.user)
        profile_completion = get_user_profile_completion(request.user)
        
        data = serializer.data
        data['profile_completion'] = profile_completion
        
        return Response(data)

class UserProfileViewSet(viewsets.ModelViewSet):
    """
    ViewSet for comprehensive user profile management.
    
    Provides full CRUD operations for user profiles with custom actions
    for completion tracking and manual verification.
    
    Endpoints Generated:
        - GET /api/v1/profiles/ - List profiles
        - POST /api/v1/profiles/ - Create profile
        - GET /api/v1/profiles/{id}/ - Retrieve profile
        - PUT /api/v1/profiles/{id}/ - Update profile
        - PATCH /api/v1/profiles/{id}/ - Partial update
        - DELETE /api/v1/profiles/{id}/ - Delete profile
        - GET /api/v1/profiles/completion/ - Profile completion
        - POST /api/v1/profiles/verify/ - Manual verification
    """
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated, IsProfileOwner]
    
    def get_queryset(self):
        """
        Filter queryset to show only current user's profile.
        
        Returns:
            QuerySet: Filtered to current user's profile only
        """
        # Users can only see their own profile
        return UserProfile.objects.filter(user=self.request.user)
    
    def perform_update(self, serializer):
        """
        Log profile updates and save changes.
        
        Args:
            serializer: Validated serializer with update data
        """
        UserActivityLogger.log_profile_update(self.request.user, self.request)
        serializer.save()
    
    @action(detail=False, methods=['get'])
    def completion(self, request):
        """
        Get profile completion percentage.
        
        URL: GET /api/v1/profiles/completion/
        
        Returns:
            Response: {"completion": 85}
        """
        completion = get_user_profile_completion(request.user)
        return Response({'completion': completion})
    
    @action(detail=False, methods=['post'])
    def verify(self, request):
        """
        Manually verify user profile (administrators only).
        
        URL: POST /api/v1/profiles/verify/
        
        Permissions:
            - Requires staff status (is_staff=True)
        
        Returns:
            Response: Success message or error
        """
        if not request.user.is_staff:
            return Response(
                {'error': 'Only administrators can verify profiles'}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        profile.is_verified = True
        profile.save()
        
        return Response({'message': 'Profile verified successfully'})