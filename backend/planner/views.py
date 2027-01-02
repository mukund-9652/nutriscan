from datetime import timedelta

from django.db.models import F
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from dashboard.models import NutritionLog
from nutriscan.ai_service import AiUnavailable, count_ai_use
from nutriscan.days import local_day
from nutriscan.person import Person
from pantry.models import PantryItem
from .models import MealPlan, MealPlanDay, GroceryItem
from .serializers import MealPlanSerializer, MealPlanListSerializer, GroceryItemSerializer
from .services import SHARE_OF_DAY, SLOTS, make_week, shopping_list, suggest_meals, swap_meal


def ai_error(error):
    return Response({'error': str(error)}, status=error.status)


def pantry_names(user, day):
    """Food at home, what expires first comes first. Expired food is left out."""
    items = (PantryItem.objects.filter(user=user).exclude(expiry_date__lt=day)
             .select_related('product').order_by(F('expiry_date').asc(nulls_last=True)))
    return [item.name for item in items if item.name]


@api_view(['POST'])
def generate_plan(request):
    person = Person(request.user)
    start = local_day(request.data.get('date'))
    names = [(start + timedelta(days=i)).strftime('%A') for i in range(7)]
    pantry = pantry_names(request.user, start)
    try:
        count_ai_use(request.user, 'plan')
        days = make_week(person, pantry, names)
    except AiUnavailable as error:
        return ai_error(error)
    if not any(meal for day in days for meal in day.values()):
        return ai_error(AiUnavailable("No meals fit all your rules this time. Please try again."))

    plan = MealPlan.objects.create(user=request.user, week_start=start)
    MealPlanDay.objects.bulk_create(
        MealPlanDay(plan=plan, day=i, **{slot: [day[slot]] if day[slot] else [] for slot in SLOTS})
        for i, day in enumerate(days))
    GroceryItem.objects.bulk_create(
        GroceryItem(plan=plan, name=name, quantity=f"for {count} meal{'s' if count > 1 else ''}")
        for name, count in shopping_list(days, pantry))
    return Response(MealPlanSerializer(plan).data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def swap(request, pk):
    plan = MealPlan.objects.filter(user=request.user, pk=pk).first()
    slot = request.data.get('slot')
    day = plan and plan.days.filter(day=number_or_none(request.data.get('day'))).first()
    if not day or slot not in SLOTS:
        return Response({'error': 'Meal not found'}, status=status.HTTP_404_NOT_FOUND)

    pantry = pantry_names(request.user, local_day(request.data.get('date')))
    planned = [m.get('name', '') for d in plan.days.all() for s in SLOTS for m in getattr(d, s)]
    try:
        count_ai_use(request.user, 'swap')
        meal = swap_meal(Person(request.user), pantry, slot, planned)
    except AiUnavailable as error:
        return ai_error(error)
    if not meal:
        return ai_error(AiUnavailable("No other meal fits your rules this time. Please try again."))

    setattr(day, slot, [meal])
    day.save()
    on_list = {name.lower() for name in plan.grocery_items.values_list('name', flat=True)}
    GroceryItem.objects.bulk_create(
        GroceryItem(plan=plan, name=name, quantity='for 1 meal')
        for name, _ in shopping_list([{slot: meal}], pantry) if name.lower() not in on_list)
    return Response(MealPlanSerializer(plan).data)


def number_or_none(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


@api_view(['POST'])
def suggest(request):
    day = local_day(request.data.get('date'))
    slot = request.data.get('meal_type')
    if slot not in ('breakfast', 'lunch', 'dinner', 'snack'):
        return Response({'error': 'Meal not found'}, status=status.HTTP_400_BAD_REQUEST)
    person = Person(request.user)
    logs = list(NutritionLog.objects.filter(user=request.user, date=day))
    left = person.calorie_target - sum(log.calories for log in logs)
    usual = person.calorie_target * SHARE_OF_DAY['snacks' if slot == 'snack' else slot]
    # Someone over their target still gets a proper, light meal
    calories = round(max(min(left, usual * 1.3), usual * 0.6))
    try:
        count_ai_use(request.user, 'suggest')
        ideas = suggest_meals(person, pantry_names(request.user, day), slot, calories, [log.food_name for log in logs])
    except AiUnavailable as error:
        return ai_error(error)
    if not ideas:
        return ai_error(AiUnavailable("No idea fits all your rules this time. Please try again."))
    return Response({'ideas': ideas})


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
    return Response(GroceryItemSerializer(plan.grocery_items.order_by('id'), many=True).data)


@api_view(['PUT'])
def toggle_grocery(request, pk):
    item = GroceryItem.objects.filter(plan__user=request.user, pk=pk).first()
    if not item:
        return Response({'error': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)
    item.is_purchased = not item.is_purchased
    item.save()
    return Response(GroceryItemSerializer(item).data)
