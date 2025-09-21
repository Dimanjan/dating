from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator


class User(AbstractUser):
    """Custom User model for the marriage platform"""
    
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
    ]
    
    USER_TYPE_CHOICES = [
        ('foreign_woman', 'Foreign Woman'),
        ('nepalese_man', 'Nepalese Man'),
    ]
    
    email = models.EmailField(unique=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES)
    phone_number = models.CharField(
        max_length=15,
        validators=[RegexValidator(
            regex=r'^\+?1?\d{9,15}$',
            message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
        )],
        blank=True
    )
    date_of_birth = models.DateField(null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'gender', 'user_type']
    
    class Meta:
        db_table = 'users'
    
    def __str__(self):
        return f"{self.email} ({self.get_user_type_display()})"
    
    @property
    def age(self):
        if self.date_of_birth:
            from datetime import date
            today = date.today()
            return today.year - self.date_of_birth.year - (
                (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
            )
        return None

class UserSettings(models.Model):
    """User settings and preferences"""
    
    PROFILE_VISIBILITY_CHOICES = [
        ('public', 'Public'),
        ('private', 'Private'),
        ('friends_only', 'Friends Only'),
    ]
    
    MESSAGE_PERMISSION_CHOICES = [
        ('everyone', 'Everyone'),
        ('matches_only', 'Matches Only'),
        ('friends_only', 'Friends Only'),
    ]
    
    THEME_CHOICES = [
        ('light', 'Light'),
        ('dark', 'Dark'),
        ('auto', 'Auto'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='settings')
    
    # Account Settings
    profile_visibility = models.CharField(
        max_length=20, 
        choices=PROFILE_VISIBILITY_CHOICES, 
        default='public'
    )
    
    # Notification Settings
    email_notifications = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=True)
    new_matches = models.BooleanField(default=True)
    new_messages = models.BooleanField(default=True)
    profile_views = models.BooleanField(default=True)
    weekly_digest = models.BooleanField(default=False)
    
    # Privacy Settings
    show_online_status = models.BooleanField(default=True)
    show_last_seen = models.BooleanField(default=True)
    allow_profile_views = models.BooleanField(default=True)
    allow_messages_from = models.CharField(
        max_length=20, 
        choices=MESSAGE_PERMISSION_CHOICES, 
        default='everyone'
    )
    
    # App Preferences
    theme = models.CharField(max_length=10, choices=THEME_CHOICES, default='light')
    language = models.CharField(max_length=10, default='en')
    timezone = models.CharField(max_length=50, default='UTC')
    
    # Safety Settings
    block_inappropriate_content = models.BooleanField(default=True)
    report_suspicious_activity = models.BooleanField(default=True)
    two_factor_auth = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_settings'
    
    def __str__(self):
        return f"Settings for {self.user.email}"
