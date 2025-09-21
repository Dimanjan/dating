from django.contrib import admin
from .models import Match, Message, Like, View, Report


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ('user1', 'user2', 'status', 'created_at', 'updated_at')
    list_filter = ('status', 'created_at', 'updated_at')
    search_fields = ('user1__email', 'user2__email')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('match', 'sender', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('sender__email', 'content')
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ('liker', 'liked', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('liker__email', 'liked__email')
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)


@admin.register(View)
class ViewAdmin(admin.ModelAdmin):
    list_display = ('viewer', 'viewed', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('viewer__email', 'viewed__email')
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('reporter', 'reported_user', 'reason', 'is_resolved', 'created_at')
    list_filter = ('reason', 'is_resolved', 'created_at')
    search_fields = ('reporter__email', 'reported_user__email', 'description')
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)
