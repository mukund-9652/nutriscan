from django.contrib import admin
from .models import NutritionLog, ActivityLog


@admin.register(NutritionLog)
class NutritionLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'food_name', 'meal_type', 'calories', 'date')
    list_filter = ('meal_type', 'date')


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'detail', 'timestamp')
    list_filter = ('action', 'timestamp')
    readonly_fields = ('user', 'action', 'detail', 'timestamp')
