from django.urls import path
from . import views

urlpatterns = [
    path('', views.ProfileListCreateView.as_view(), name='profile-list-create'),
    path('<int:pk>/', views.ProfileDetailView.as_view(), name='profile-detail'),
    path('photos/', views.PhotoListCreateView.as_view(), name='photo-list-create'),
    path('photos/<int:pk>/', views.PhotoDetailView.as_view(), name='photo-detail'),
    path('preferences/', views.PreferenceView.as_view(), name='preference'),
    path('recommended/', views.recommended_profiles, name='recommended-profiles'),
    path('me/', views.my_profile, name='my-profile'),
    path('stats/', views.profile_stats, name='profile-stats'),
]
