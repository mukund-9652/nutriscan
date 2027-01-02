from django.db import models
from django.contrib.auth.models import User


ACTIVITY_CHOICES = [
    ('sedentary', 'Sedentary'),
    ('light', 'Lightly Active'),
    ('moderate', 'Moderately Active'),
    ('active', 'Very Active'),
    ('extra', 'Extra Active'),
]

GOAL_CHOICES = [
    ('lose', 'Lose Weight'),
    ('gain', 'Gain Muscle'),
    ('maintain', 'Maintain Weight'),
]

GENDER_CHOICES = [
    ('male', 'Male'),
    ('female', 'Female'),
    ('other', 'Other'),
]

ALLERGEN_CHOICES = [
    ('peanuts', 'Peanuts'),
    ('tree_nuts', 'Tree Nuts'),
    ('milk', 'Milk/Dairy'),
    ('eggs', 'Eggs'),
    ('wheat', 'Wheat/Gluten'),
    ('soy', 'Soy'),
    ('fish', 'Fish'),
    ('shellfish', 'Shellfish'),
    ('sesame', 'Sesame'),
]

RESTRICTION_CHOICES = [
    ('vegan', 'Vegan'),
    ('vegetarian', 'Vegetarian'),
    ('keto', 'Keto'),
    ('diabetic', 'Diabetic'),
    ('halal', 'Halal'),
    ('kosher', 'Kosher'),
    ('lactose_free', 'Lactose Free'),
    ('gluten_free', 'Gluten Free'),
]


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    age = models.PositiveIntegerField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)
    height_cm = models.FloatField(null=True, blank=True)
    weight_kg = models.FloatField(null=True, blank=True)
    activity_level = models.CharField(max_length=10, choices=ACTIVITY_CHOICES, default='moderate')
    goal = models.CharField(max_length=10, choices=GOAL_CHOICES, default='maintain')
    smokes = models.BooleanField(default=False)
    smoking_frequency = models.CharField(max_length=15, blank=True, default='', choices=[
        ('occasional', 'Occasional'), ('daily', 'Daily'), ('heavy', 'Heavy (10+/day)'),
    ])
    drinks_alcohol = models.BooleanField(default=False)
    drinking_frequency = models.CharField(max_length=15, blank=True, default='', choices=[
        ('social', 'Social (1-2/month)'), ('weekly', 'Weekly'), ('frequent', 'Frequent (3+/week)'), ('daily', 'Daily'),
    ])
    has_diabetes = models.BooleanField(default=False)
    diabetes_type = models.CharField(max_length=10, blank=True, default='', choices=[('type1', 'Type 1'), ('type2', 'Type 2'), ('pre', 'Pre-diabetic')])
    has_hypertension = models.BooleanField(default=False)
    has_cholesterol = models.BooleanField(default=False)
    meal_preference = models.TextField(blank=True, default='', help_text='Free-text meal preferences, e.g. "I prefer Indian food, no raw fish"')

    def __str__(self):
        return f"{self.user.username}'s profile"

    @property
    def bmi(self):
        if self.height_cm and self.weight_kg:
            height_m = self.height_cm / 100
            return round(self.weight_kg / (height_m ** 2), 1)
        return None

    @property
    def bmi_category(self):
        bmi = self.bmi
        if bmi is None:
            return None
        if bmi < 18.5:
            return 'Underweight'
        if bmi < 25:
            return 'Normal'
        if bmi < 30:
            return 'Overweight'
        return 'Obese'

    @property
    def daily_calorie_target(self):
        if not all([self.age, self.gender, self.height_cm, self.weight_kg]):
            return None
        if self.gender == 'male':
            bmr = 10 * self.weight_kg + 6.25 * self.height_cm - 5 * self.age + 5
        else:
            bmr = 10 * self.weight_kg + 6.25 * self.height_cm - 5 * self.age - 161
        multipliers = {'sedentary': 1.2, 'light': 1.375, 'moderate': 1.55, 'active': 1.725, 'extra': 1.9}
        tdee = bmr * multipliers.get(self.activity_level, 1.55)
        adjustments = {'lose': -500, 'gain': 300, 'maintain': 0}
        lowest = 1500 if self.gender == 'male' else 1200
        return max(round(tdee + adjustments.get(self.goal, 0)), lowest)


DRINK_TYPE_CHOICES = [
    ('beer', 'Beer'),
    ('wine', 'Wine'),
    ('spirits', 'Spirits/Liquor'),
    ('cocktail', 'Cocktail'),
    ('other', 'Other'),
]


class DrinkLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='drink_logs')
    drink_type = models.CharField(max_length=10, choices=DRINK_TYPE_CHOICES)
    quantity = models.PositiveIntegerField(default=1, help_text='Number of drinks')
    logged_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-logged_at']

    def __str__(self):
        return f"{self.user.username} - {self.quantity}x {self.drink_type} - {self.logged_at}"


class Allergy(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='allergies')
    allergen = models.CharField(max_length=20, choices=ALLERGEN_CHOICES)

    class Meta:
        unique_together = ['user', 'allergen']

    def __str__(self):
        return f"{self.user.username} - {self.allergen}"


class DietaryRestriction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='restrictions')
    restriction = models.CharField(max_length=20, choices=RESTRICTION_CHOICES)

    class Meta:
        unique_together = ['user', 'restriction']

    def __str__(self):
        return f"{self.user.username} - {self.restriction}"
