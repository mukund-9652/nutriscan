from rest_framework import serializers
from .models import NutritionLog


class NutritionLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = NutritionLog
        fields = ['id', 'date', 'meal_type', 'food_name', 'calories', 'protein', 'carbs', 'fat', 'fiber']
        read_only_fields = ['id']
