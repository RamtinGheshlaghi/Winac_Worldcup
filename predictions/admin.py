from django.contrib import admin
from .models import Team, Match, Prediction

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('name', 'flag_code')
    search_fields = ('name',)

@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ('home_team', 'away_team', 'start_time', 'status', 'home_score', 'away_score')
    list_filter = ('status', 'start_time')
    search_fields = ('home_team__name', 'away_team__name')
    ordering = ('start_time',)

@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    list_display = ('user', 'predicted_home_score', 'predicted_away_score', 'match', 'points_earned', 'submitted_at')
    list_filter = ('points_earned', 'match__status')
    search_fields = ('user__username', 'match__home_team__name', 'match__away_team__name')
