from datetime import date, timedelta
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from accounts.models import UserProfile
from pantry.models import PantryItem
from .models import MealPlan, MealPlanDay, GroceryItem
from .serializers import MealPlanSerializer, MealPlanListSerializer, GroceryItemSerializer
from .services import generate_meal_plan_with_ollama


@api_view(['POST'])
def generate_plan(request):
    profile = UserProfile.objects.filter(user=request.user).first()
    if not profile:
        return Response({'error': 'Please set up your profile first'}, status=status.HTTP_400_BAD_REQUEST)

    pantry_items = list(
        PantryItem.objects.filter(user=request.user).values_list('custom_name', flat=True)
    ) + list(
        PantryItem.objects.filter(user=request.user, product__isnull=False)
        .values_list('product__name', flat=True)
    )
    pantry_items = [p for p in pantry_items if p]

    allergies = list(request.user.allergies.values_list('allergen', flat=True))
    restrictions = list(request.user.restrictions.values_list('restriction', flat=True))

    health_conditions = []
    if profile.has_diabetes:
        health_conditions.append(f"diabetes ({profile.diabetes_type or 'unspecified'})")
    if profile.has_hypertension:
        health_conditions.append('hypertension (high blood pressure)')
    if profile.has_cholesterol:
        health_conditions.append('high cholesterol')
    if profile.smokes:
        health_conditions.append('smoker (needs extra vitamin C and antioxidants)')
    if profile.drinks_alcohol:
        health_conditions.append('drinks alcohol (needs liver-supporting foods, B vitamins)')

    user_profile = {
        'goal': profile.goal,
        'daily_calorie_target': profile.daily_calorie_target or 2000,
        'activity_level': profile.activity_level,
        'health_conditions': health_conditions,
        'meal_preference': profile.meal_preference or '',
    }

    plan_data, error = generate_meal_plan_with_ollama(user_profile, pantry_items, allergies, restrictions)
    if error:
        return Response({'error': error}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

    today = date.today()
    week_start = today - timedelta(days=today.weekday())

    meal_plan = MealPlan.objects.create(user=request.user, week_start=week_start)

    for day_data in plan_data.get('days', []):
        MealPlanDay.objects.create(
            plan=meal_plan,
            day=day_data.get('day', 0),
            breakfast=day_data.get('breakfast', []),
            lunch=day_data.get('lunch', []),
            dinner=day_data.get('dinner', []),
            snacks=day_data.get('snacks', []),
        )

    for item in plan_data.get('grocery_list', []):
        GroceryItem.objects.create(
            plan=meal_plan,
            name=item.get('name', ''),
            quantity=item.get('quantity', ''),
            unit=item.get('unit', ''),
            category=item.get('category', ''),
        )

    return Response(MealPlanSerializer(meal_plan).data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def list_plans(request):
    plans = MealPlan.objects.filter(user=request.user)
    return Response(MealPlanListSerializer(plans, many=True).data)


@api_view(['GET'])
def plan_detail(request, pk):
    plan = MealPlan.objects.filter(user=request.user, pk=pk).first()
    if not plan:
        return Response({'error': 'Plan not found'}, status=status.HTTP_404_NOT_FOUND)
    return Response(MealPlanSerializer(plan).data)


@api_view(['GET'])
def grocery_list(request, pk):
    plan = MealPlan.objects.filter(user=request.user, pk=pk).first()
    if not plan:
        return Response({'error': 'Plan not found'}, status=status.HTTP_404_NOT_FOUND)
    items = plan.grocery_items.all()
    return Response(GroceryItemSerializer(items, many=True).data)


@api_view(['PUT'])
def toggle_grocery(request, pk):
    item = GroceryItem.objects.filter(plan__user=request.user, pk=pk).first()
    if not item:
        return Response({'error': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)
    item.is_purchased = not item.is_purchased
    item.save()
    return Response(GroceryItemSerializer(item).data)
