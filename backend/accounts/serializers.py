from django.contrib.auth.models import User
from rest_framework import serializers
from .models import UserProfile, Allergy, DietaryRestriction, DrinkLog


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']
        read_only_fields = ['id']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        UserProfile.objects.create(user=user)
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    bmi = serializers.FloatField(read_only=True)
    bmi_category = serializers.CharField(read_only=True)
    daily_calorie_target = serializers.IntegerField(read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = UserProfile
        fields = ['username', 'age', 'gender', 'height_cm', 'weight_kg',
                  'activity_level', 'goal', 'bmi', 'bmi_category', 'daily_calorie_target',
                  'smokes', 'smoking_frequency', 'drinks_alcohol', 'drinking_frequency',
                  'has_diabetes', 'diabetes_type',
                  'has_hypertension', 'has_cholesterol', 'meal_preference']


class AllergySerializer(serializers.ModelSerializer):
    class Meta:
        model = Allergy
        fields = ['id', 'allergen']
        read_only_fields = ['id']


class DietaryRestrictionSerializer(serializers.ModelSerializer):
    class Meta:
        model = DietaryRestriction
        fields = ['id', 'restriction']
        read_only_fields = ['id']


class DrinkLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = DrinkLog
        fields = ['id', 'drink_type', 'quantity', 'logged_at']
        read_only_fields = ['id', 'logged_at']
