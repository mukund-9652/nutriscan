from django.db import models
from django.contrib.auth.models import User


MEAL_TYPE_CHOICES = [
    ('breakfast', 'Breakfast'),
    ('lunch', 'Lunch'),
    ('dinner', 'Dinner'),
    ('snack', 'Snack'),
]


class NutritionLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='nutrition_logs')
    date = models.DateField()
    meal_type = models.CharField(max_length=10, choices=MEAL_TYPE_CHOICES)
    food_name = models.CharField(max_length=200)
    calories = models.FloatField(default=0)
    protein = models.FloatField(default=0)
    carbs = models.FloatField(default=0)
    fat = models.FloatField(default=0)
    fiber = models.FloatField(default=0)

    class Meta:
        ordering = ['-date', 'meal_type']

    def __str__(self):
        return f"{self.food_name} - {self.date}"


class NutritionCache(models.Model):
    query = models.CharField(max_length=300, unique=True, db_index=True)
    food_name = models.CharField(max_length=300)
    calories = models.FloatField()
    protein = models.FloatField()
    carbs = models.FloatField()
    fat = models.FloatField()
    fiber = models.FloatField(default=0)
    serving = models.CharField(max_length=100, default='')
    source = models.CharField(max_length=20, default='usda')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.query} → {self.food_name}"


class ActivityLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activity_logs')
    action = models.CharField(max_length=50)
    detail = models.TextField(blank=True, default='')
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.user.username} - {self.action} - {self.timestamp}"
