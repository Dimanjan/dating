from rest_framework import generics, permissions, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from .models import Profile, Photo, Preference
from .serializers import ProfileSerializer, ProfileListSerializer, ProfileDetailSerializer, PreferenceSerializer, PhotoSerializer


class ProfileListCreateView(generics.ListCreateAPIView):
    """List and create profiles"""
    queryset = Profile.objects.all()
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['country', 'city', 'religion', 'education_level']
    search_fields = ['first_name', 'last_name', 'bio', 'occupation']
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return ProfileListSerializer
        return ProfileSerializer
    
    def get_queryset(self):
        user = self.request.user
        # Only show profiles of opposite user type
        if user.user_type == 'foreign_woman':
            return Profile.objects.filter(user__user_type='nepalese_man')
        else:
            return Profile.objects.filter(user__user_type='foreign_woman')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ProfileDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a profile"""
    queryset = Profile.objects.all()
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return ProfileDetailSerializer
        return ProfileSerializer
    
    def get_object(self):
        profile = super().get_object()
        # Track profile view
        from matching.models import View
        if profile.user != self.request.user:
            View.objects.get_or_create(
                viewer=self.request.user,
                viewed=profile.user
            )
        return profile


class PhotoListCreateView(generics.ListCreateAPIView):
    """List and create photos for a user"""
    serializer_class = PhotoSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Photo.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class PhotoDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a photo"""
    serializer_class = PhotoSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Photo.objects.filter(user=self.request.user)


class PreferenceView(generics.RetrieveUpdateAPIView):
    """Get and update user preferences"""
    serializer_class = PreferenceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        preference, created = Preference.objects.get_or_create(user=self.request.user)
        return preference


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def recommended_profiles(request):
    """Get recommended profiles based on user preferences"""
    user = request.user
    
    try:
        preferences = user.preferences
    except Preference.DoesNotExist:
        preferences = Preference.objects.create(user=user)
    
    # Base queryset for opposite user type
    if user.user_type == 'foreign_woman':
        queryset = Profile.objects.filter(user__user_type='nepalese_man')
    else:
        queryset = Profile.objects.filter(user__user_type='foreign_woman')
    
    # Apply filters based on preferences
    if preferences.min_age or preferences.max_age:
        from datetime import date, timedelta
        today = date.today()
        
        if preferences.min_age:
            max_birth_date = today - timedelta(days=preferences.min_age * 365)
            queryset = queryset.filter(user__date_of_birth__lte=max_birth_date)
        
        if preferences.max_age:
            min_birth_date = today - timedelta(days=preferences.max_age * 365)
            queryset = queryset.filter(user__date_of_birth__gte=min_birth_date)
    
    if preferences.min_height:
        queryset = queryset.filter(height__gte=preferences.min_height)
    
    if preferences.max_height:
        queryset = queryset.filter(height__lte=preferences.max_height)
    
    if preferences.education_preference != 'any':
        queryset = queryset.filter(education_level=preferences.education_preference)
    
    if preferences.religion_preference:
        queryset = queryset.filter(religion=preferences.religion_preference)
    
    if preferences.country_preference:
        queryset = queryset.filter(country=preferences.country_preference)
    
    # Exclude already liked profiles
    liked_users = user.likes_given.values_list('liked', flat=True)
    queryset = queryset.exclude(user__in=liked_users)
    
    # Exclude blocked matches
    blocked_matches = user.matches_initiated.filter(status='blocked').values_list('user2', flat=True)
    queryset = queryset.exclude(user__in=blocked_matches)
    
    serializer = ProfileListSerializer(queryset[:20], many=True)
    return Response(serializer.data)


@api_view(['GET', 'PUT', 'PATCH'])
@permission_classes([permissions.IsAuthenticated])
def my_profile(request):
    """Get and update current user's profile"""
    try:
        profile = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        if request.method == 'GET':
            return Response({'error': 'Profile not found'}, status=404)
        # Create profile if it doesn't exist for PUT/PATCH
        profile = Profile.objects.create(user=request.user)
    
    if request.method == 'GET':
        serializer = ProfileDetailSerializer(profile)
        return Response(serializer.data)
    
    elif request.method in ['PUT', 'PATCH']:
        partial = request.method == 'PATCH'
        serializer = ProfileSerializer(profile, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response(ProfileDetailSerializer(profile).data)
        return Response(serializer.errors, status=400)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def profile_stats(request):
    """Get profile statistics and completion status"""
    try:
        profile = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        return Response({
            'completion_percentage': 0,
            'missing_fields': ['Profile not created'],
            'photo_count': 0,
            'profile_views': 0,
            'likes_received': 0
        })
    
    # Calculate completion percentage
    required_fields = ['first_name', 'last_name', 'bio', 'city', 'country', 'occupation', 'education_level', 'religion']
    completed_fields = []
    missing_fields = []
    
    for field in required_fields:
        value = getattr(profile, field, None)
        if value and str(value).strip():
            completed_fields.append(field)
        else:
            missing_fields.append(field.replace('_', ' ').title())
    
    # Bonus points for photos and preferences
    photo_count = Photo.objects.filter(user=request.user).count()
    has_preferences = hasattr(request.user, 'preferences')
    
    total_possible = len(required_fields) + 2  # +2 for photos and preferences
    total_completed = len(completed_fields) + (1 if photo_count > 0 else 0) + (1 if has_preferences else 0)
    completion_percentage = round((total_completed / total_possible) * 100)
    
    # Get statistics
    from matching.models import View, Like
    profile_views = View.objects.filter(viewed=request.user).count()
    likes_received = Like.objects.filter(liked=request.user).count()
    
    return Response({
        'completion_percentage': completion_percentage,
        'missing_fields': missing_fields if completion_percentage < 100 else [],
        'photo_count': photo_count,
        'profile_views': profile_views,
        'likes_received': likes_received,
        'completed_fields': len(completed_fields),
        'total_fields': len(required_fields)
    })
