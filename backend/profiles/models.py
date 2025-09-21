from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Profile(models.Model):
    """User profile with detailed information"""
    
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    
    # Basic Information
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    bio = models.TextField(max_length=1000, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    
    # Location Information
    country = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    willing_to_relocate = models.BooleanField(default=True)
    
    # Physical Attributes
    height = models.PositiveIntegerField(help_text="Height in cm", null=True, blank=True)
    weight = models.PositiveIntegerField(help_text="Weight in kg", null=True, blank=True)
    body_type = models.CharField(
        max_length=20,
        choices=[
            ('slim', 'Slim'),
            ('average', 'Average'),
            ('athletic', 'Athletic'),
            ('curvy', 'Curvy'),
            ('plus_size', 'Plus Size'),
        ],
        blank=True
    )
    
    # Education and Career
    education_level = models.CharField(
        max_length=50,
        choices=[
            ('high_school', 'High School'),
            ('bachelor', 'Bachelor\'s Degree'),
            ('master', 'Master\'s Degree'),
            ('phd', 'PhD'),
            ('other', 'Other'),
        ],
        blank=True
    )
    occupation = models.CharField(max_length=100, blank=True)
    annual_income = models.PositiveIntegerField(null=True, blank=True)
    
    # Lifestyle
    religion = models.CharField(max_length=50, blank=True)
    smoking = models.CharField(
        max_length=20,
        choices=[
            ('never', 'Never'),
            ('occasionally', 'Occasionally'),
            ('regularly', 'Regularly'),
        ],
        default='never'
    )
    drinking = models.CharField(
        max_length=20,
        choices=[
            ('never', 'Never'),
            ('occasionally', 'Occasionally'),
            ('regularly', 'Regularly'),
        ],
        default='never'
    )
    
    # Relationship Preferences
    looking_for = models.CharField(
        max_length=50,
        choices=[
            ('marriage', 'Marriage'),
            ('serious_relationship', 'Serious Relationship'),
            ('friendship', 'Friendship'),
        ],
        default='marriage'
    )
    
    # Additional Information
    languages = models.CharField(max_length=200, blank=True, help_text="Comma-separated list of languages")
    hobbies = models.TextField(blank=True)
    family_background = models.TextField(blank=True)
    
    # Verification
    is_profile_complete = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'profiles'
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.user.email})"
    
    def save(self, *args, **kwargs):
        # Check if profile is complete
        required_fields = ['first_name', 'last_name', 'country', 'city']
        self.is_profile_complete = all(getattr(self, field) for field in required_fields)
        super().save(*args, **kwargs)


class Photo(models.Model):
    """User photos for gallery"""
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='user_photos/')
    caption = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'photos'
        ordering = ['-is_primary', 'uploaded_at']
    
    def __str__(self):
        return f"{self.user.email} - {self.caption or 'Photo'}"
    
    def save(self, *args, **kwargs):
        # Ensure only one primary photo per user
        if self.is_primary:
            Photo.objects.filter(user=self.user, is_primary=True).update(is_primary=False)
        super().save(*args, **kwargs)


class Preference(models.Model):
    """User preferences for matching"""
    
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='preferences')
    
    # Age preferences
    min_age = models.PositiveIntegerField(default=18, validators=[MinValueValidator(18), MaxValueValidator(100)])
    max_age = models.PositiveIntegerField(default=50, validators=[MinValueValidator(18), MaxValueValidator(100)])
    
    # Height preferences (in cm)
    min_height = models.PositiveIntegerField(null=True, blank=True)
    max_height = models.PositiveIntegerField(null=True, blank=True)
    
    # Education preferences
    education_preference = models.CharField(
        max_length=50,
        choices=[
            ('any', 'Any'),
            ('high_school', 'High School or above'),
            ('bachelor', 'Bachelor\'s or above'),
            ('master', 'Master\'s or above'),
        ],
        default='any'
    )
    
    # Lifestyle preferences
    religion_preference = models.CharField(max_length=50, blank=True)
    smoking_preference = models.CharField(
        max_length=20,
        choices=[
            ('any', 'Any'),
            ('never', 'Never'),
            ('occasionally', 'Occasionally or less'),
        ],
        default='any'
    )
    drinking_preference = models.CharField(
        max_length=20,
        choices=[
            ('any', 'Any'),
            ('never', 'Never'),
            ('occasionally', 'Occasionally or less'),
        ],
        default='any'
    )
    
    # Location preferences
    country_preference = models.CharField(max_length=100, blank=True)
    willing_to_relocate_preference = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'preferences'
    
    def __str__(self):
        return f"Preferences for {self.user.email}"
