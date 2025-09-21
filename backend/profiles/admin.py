from django.contrib import admin
from .models import Profile, Photo, Preference


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'first_name', 'last_name', 'country', 'city', 'is_profile_complete', 'is_verified', 'created_at')
    list_filter = ('country', 'city', 'religion', 'education_level', 'is_profile_complete', 'is_verified', 'created_at')
    search_fields = ('first_name', 'last_name', 'user__email', 'bio', 'occupation')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at', 'is_profile_complete')


@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ('user', 'caption', 'is_primary', 'uploaded_at')
    list_filter = ('is_primary', 'uploaded_at')
    search_fields = ('user__email', 'caption')
    ordering = ('-uploaded_at',)


@admin.register(Preference)
class PreferenceAdmin(admin.ModelAdmin):
    list_display = ('user', 'min_age', 'max_age', 'education_preference', 'country_preference', 'created_at')
    list_filter = ('education_preference', 'country_preference', 'created_at')
    search_fields = ('user__email',)
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')
