from django.urls import path
from . import views

urlpatterns = [
    path('matches/', views.MatchListView.as_view(), name='match-list'),
    path('matches/create/', views.MatchCreateView.as_view(), name='match-create'),
    path('matches/<int:match_id>/respond/', views.respond_to_match, name='match-respond'),
    path('matches/<int:match_id>/messages/', views.MessageListCreateView.as_view(), name='message-list-create'),
    path('likes/', views.LikeListView.as_view(), name='like-list'),
    path('views/', views.ViewListView.as_view(), name='view-list'),
    path('reports/', views.ReportCreateView.as_view(), name='report-create'),
    path('stats/', views.match_stats, name='match-stats'),
]
