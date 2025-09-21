from rest_framework import serializers
from .models import Match, Message, Like, View, Report
from profiles.serializers import ProfileListSerializer


class MatchSerializer(serializers.ModelSerializer):
    user1_profile = ProfileListSerializer(source='user1.profile', read_only=True)
    user2_profile = ProfileListSerializer(source='user2.profile', read_only=True)
    
    class Meta:
        model = Match
        fields = ('id', 'user1', 'user2', 'status', 'created_at', 'updated_at', 'user1_profile', 'user2_profile')
        read_only_fields = ('id', 'user1', 'user2', 'created_at', 'updated_at')


class MessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.profile.first_name', read_only=True)
    
    class Meta:
        model = Message
        fields = ('id', 'match', 'sender', 'content', 'is_read', 'created_at', 'sender_name')
        read_only_fields = ('id', 'sender', 'created_at')


class LikeSerializer(serializers.ModelSerializer):
    liked_profile = ProfileListSerializer(source='liked.profile', read_only=True)
    
    class Meta:
        model = Like
        fields = ('id', 'liker', 'liked', 'created_at', 'liked_profile')
        read_only_fields = ('id', 'liker', 'created_at')


class ViewSerializer(serializers.ModelSerializer):
    viewed_profile = ProfileListSerializer(source='viewed.profile', read_only=True)
    
    class Meta:
        model = View
        fields = ('id', 'viewer', 'viewed', 'created_at', 'viewed_profile')
        read_only_fields = ('id', 'viewer', 'created_at')


class ReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = ('id', 'reporter', 'reported_user', 'reason', 'description', 'is_resolved', 'created_at')
        read_only_fields = ('id', 'reporter', 'is_resolved', 'created_at')
