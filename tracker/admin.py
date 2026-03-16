from django.contrib import admin
from .models import Task, DailyLog, StreakProfile

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'date', 'is_complete', 'points']
    list_filter = ['category', 'is_complete', 'date']

@admin.register(DailyLog)
class DailyLogAdmin(admin.ModelAdmin):
    list_display = ['date', 'tasks_done', 'tasks_total', 'points_earned', 'all_complete']

@admin.register(StreakProfile)
class StreakProfileAdmin(admin.ModelAdmin):
    list_display = ['current_streak', 'longest_streak', 'total_points', 'level', 'level_name']
