from datetime import timedelta

from django.db import models
from django.contrib.auth.models import User


class MealPlan(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='meal_plans')
    week_start = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - Week of {self.week_start}"


class MealPlanDay(models.Model):
    plan = models.ForeignKey(MealPlan, on_delete=models.CASCADE, related_name='days')
    day = models.IntegerField()  # Days after the plan's first day
    breakfast = models.JSONField(default=list)
    lunch = models.JSONField(default=list)
    dinner = models.JSONField(default=list)
    snacks = models.JSONField(default=list)

    class Meta:
        ordering = ['day']
        unique_together = ['plan', 'day']

    @property
    def date(self):
        return self.plan.week_start + timedelta(days=self.day)

    def __str__(self):
        return f"{self.date} - {self.plan}"


class GroceryItem(models.Model):
    plan = models.ForeignKey(MealPlan, on_delete=models.CASCADE, related_name='grocery_items')
    name = models.CharField(max_length=200)
    quantity = models.CharField(max_length=50, blank=True)
    unit = models.CharField(max_length=30, blank=True)
    category = models.CharField(max_length=50, blank=True)
    is_purchased = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} - {'done' if self.is_purchased else 'pending'}"
