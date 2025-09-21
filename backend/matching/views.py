from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Q
from .models import Match, Message, Like, View, Report
from .serializers import MatchSerializer, MessageSerializer, LikeSerializer, ViewSerializer, ReportSerializer


class MatchListView(generics.ListAPIView):
    """List user's matches"""
    serializer_class = MatchSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        return Match.objects.filter(
            Q(user1=user) | Q(user2=user),
            status='accepted'
        ).order_by('-updated_at')


class MatchCreateView(generics.CreateAPIView):
    """Create a new match (like someone)"""
    serializer_class = MatchSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        user1 = request.user
        user2_id = request.data.get('user2')
        
        if not user2_id:
            return Response({'error': 'user2 is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            user2 = User.objects.get(id=user2_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        
        if user1 == user2:
            return Response({'error': 'Cannot match with yourself'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if match already exists
        existing_match = Match.objects.filter(
            Q(user1=user1, user2=user2) | Q(user1=user2, user2=user1)
        ).first()
        
        if existing_match:
            return Response({'error': 'Match already exists'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Create match
        match = Match.objects.create(user1=user1, user2=user2, status='pending')
        
        # Create like
        Like.objects.get_or_create(liker=user1, liked=user2)
        
        # Check if it's a mutual match
        mutual_like = Like.objects.filter(liker=user2, liked=user1).first()
        if mutual_like:
            match.status = 'accepted'
            match.save()
        
        serializer = self.get_serializer(match)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def respond_to_match(request, match_id):
    """Respond to a match (accept/reject)"""
    try:
        match = Match.objects.get(id=match_id, user2=request.user)
    except Match.DoesNotExist:
        return Response({'error': 'Match not found'}, status=status.HTTP_404_NOT_FOUND)
    
    action = request.data.get('action')
    if action not in ['accept', 'reject']:
        return Response({'error': 'Invalid action'}, status=status.HTTP_400_BAD_REQUEST)
    
    if action == 'accept':
        match.status = 'accepted'
        # Create mutual like
        Like.objects.get_or_create(liker=request.user, liked=match.user1)
    else:
        match.status = 'rejected'
    
    match.save()
    
    serializer = MatchSerializer(match)
    return Response(serializer.data)


class MessageListCreateView(generics.ListCreateAPIView):
    """List and create messages for a match"""
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        match_id = self.kwargs['match_id']
        return Message.objects.filter(match_id=match_id).order_by('created_at')
    
    def perform_create(self, serializer):
        match_id = self.kwargs['match_id']
        match = Match.objects.get(id=match_id)
        serializer.save(sender=self.request.user, match=match)


class LikeListView(generics.ListAPIView):
    """List user's likes"""
    serializer_class = LikeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Like.objects.filter(liker=self.request.user).order_by('-created_at')


class ViewListView(generics.ListAPIView):
    """List profiles viewed by user"""
    serializer_class = ViewSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return View.objects.filter(viewer=self.request.user).order_by('-created_at')


class ReportCreateView(generics.CreateAPIView):
    """Create a report"""
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save(reporter=self.request.user)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def match_stats(request):
    """Get user's match statistics"""
    user = request.user
    
    likes_given = Like.objects.filter(liker=user).count()
    likes_received = Like.objects.filter(liked=user).count()
    matches = Match.objects.filter(
        Q(user1=user) | Q(user2=user),
        status='accepted'
    ).count()
    views_given = View.objects.filter(viewer=user).count()
    views_received = View.objects.filter(viewed=user).count()
    
    return Response({
        'likes_given': likes_given,
        'likes_received': likes_received,
        'matches': matches,
        'views_given': views_given,
        'views_received': views_received,
    })
