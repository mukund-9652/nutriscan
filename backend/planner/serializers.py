from rest_framework import serializers
from .models import MealPlan, MealPlanDay, GroceryItem


class MealPlanDaySerializer(serializers.ModelSerializer):
    day_name = serializers.SerializerMethodField()

    class Meta:
        model = MealPlanDay
        fields = ['id', 'day', 'day_name', 'breakfast', 'lunch', 'dinner', 'snacks']

    def get_day_name(self, obj):
        return MealPlanDay.DAY_NAMES[obj.day]


class GroceryItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = GroceryItem
        fields = ['id', 'name', 'quantity', 'unit', 'category', 'is_purchased']


class MealPlanSerializer(serializers.ModelSerializer):
    days = MealPlanDaySerializer(many=True, read_only=True)

    class Meta:
        model = MealPlan
        fields = ['id', 'week_start', 'created_at', 'days']


class MealPlanListSerializer(serializers.ModelSerializer):
    class Meta:
        model = MealPlan
        fields = ['id', 'week_start', 'created_at']
