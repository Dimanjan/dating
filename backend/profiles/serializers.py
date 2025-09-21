from rest_framework import serializers
from .models import Profile, Photo, Preference


class PhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Photo
        fields = ('id', 'image', 'caption', 'is_primary', 'uploaded_at')
        read_only_fields = ('id', 'uploaded_at')


class ProfileSerializer(serializers.ModelSerializer):
    photos = serializers.SerializerMethodField()
    user = serializers.StringRelatedField(read_only=True)
    
    class Meta:
        model = Profile
        fields = '__all__'
        read_only_fields = ('user', 'is_profile_complete', 'is_verified', 'created_at', 'updated_at')
    
    def get_photos(self, obj):
        photos = Photo.objects.filter(user=obj.user)
        return PhotoSerializer(photos, many=True).data


class ProfileListSerializer(serializers.ModelSerializer):
    """Simplified serializer for profile listings"""
    user = serializers.StringRelatedField(read_only=True)
    primary_photo = serializers.SerializerMethodField()
    age = serializers.SerializerMethodField()
    
    class Meta:
        model = Profile
        fields = ('id', 'user', 'first_name', 'last_name', 'age', 'country', 'city', 'height', 'occupation', 'primary_photo')
    
    def get_primary_photo(self, obj):
        primary_photo = Photo.objects.filter(user=obj.user, is_primary=True).first()
        if primary_photo:
            return PhotoSerializer(primary_photo).data
        return None
    
    def get_age(self, obj):
        return obj.user.age if obj.user.age else None


class ProfileDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for profile view"""
    photos = serializers.SerializerMethodField()
    user = serializers.StringRelatedField(read_only=True)
    age = serializers.SerializerMethodField()
    
    class Meta:
        model = Profile
        fields = '__all__'
        read_only_fields = ('user', 'is_profile_complete', 'is_verified', 'created_at', 'updated_at')
    
    def get_photos(self, obj):
        photos = Photo.objects.filter(user=obj.user)
        return PhotoSerializer(photos, many=True).data
    
    def get_age(self, obj):
        return obj.user.age if obj.user.age else None


class PreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Preference
        fields = '__all__'
        read_only_fields = ('user', 'created_at', 'updated_at')
