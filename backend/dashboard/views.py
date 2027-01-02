import re
from datetime import timedelta
from django.db.models import Sum
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from nutriscan.days import local_day
from .models import NutritionLog, ActivityLog
from .serializers import NutritionLogSerializer


def log_activity(user, action, detail=''):
    ActivityLog.objects.create(user=user, action=action, detail=detail)


@api_view(['POST'])
def log_nutrition(request):
    many = isinstance(request.data, list)
    serializer = NutritionLogSerializer(data=request.data[:20] if many else request.data, many=many)
    serializer.is_valid(raise_exception=True)
    serializer.save(user=request.user)
    for food in serializer.data if many else [serializer.data]:
        log_activity(request.user, 'meal_logged', f"{food['food_name']} ({food['calories']} kcal)")
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['PUT', 'DELETE'])
def meal_detail(request, pk):
    try:
        log = NutritionLog.objects.get(pk=pk, user=request.user)
    except NutritionLog.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    if request.method == 'DELETE':
        log_activity(request.user, 'meal_deleted', log.food_name)
        log.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    serializer = NutritionLogSerializer(log, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    log_activity(request.user, 'meal_edited', log.food_name)
    return Response(serializer.data)


@api_view(['GET'])
def today_summary(request):
    today = local_day(request.query_params.get('date'))
    logs = NutritionLog.objects.filter(user=request.user, date=today)
    totals = logs.aggregate(
        calories=Sum('calories'),
        protein=Sum('protein'),
        carbs=Sum('carbs'),
        fat=Sum('fat'),
        fiber=Sum('fiber'),
    )
    totals = {k: v or 0 for k, v in totals.items()}
    return Response({
        'date': today,
        'totals': totals,
        'meals': NutritionLogSerializer(logs, many=True).data,
    })


@api_view(['GET'])
def week_summary(request):
    # The last seven days, so that Monday isn't an empty chart
    week_start = local_day(request.query_params.get('date')) - timedelta(days=6)
    days = []
    for i in range(7):
        d = week_start + timedelta(days=i)
        totals = NutritionLog.objects.filter(user=request.user, date=d).aggregate(
            calories=Sum('calories'),
            protein=Sum('protein'),
            carbs=Sum('carbs'),
            fat=Sum('fat'),
        )
        days.append({
            'date': d,
            'day_name': d.strftime('%A'),
            'calories': totals['calories'] or 0,
            'protein': totals['protein'] or 0,
            'carbs': totals['carbs'] or 0,
            'fat': totals['fat'] or 0,
        })
    return Response(days)


COMMON_FOODS = {
    'top ramen': {'calories': 380, 'protein': 8, 'carbs': 52, 'fat': 14, 'fiber': 2, 'serving': '1 packet'},
    'maggi': {'calories': 360, 'protein': 7, 'carbs': 50, 'fat': 13, 'fiber': 2, 'serving': '1 packet'},
    'instant noodles': {'calories': 380, 'protein': 8, 'carbs': 52, 'fat': 14, 'fiber': 2, 'serving': '1 packet'},
    'white rice': {'calories': 206, 'protein': 4, 'carbs': 45, 'fat': 0, 'fiber': 1, 'serving': '1 cup cooked'},
    'brown rice': {'calories': 216, 'protein': 5, 'carbs': 45, 'fat': 2, 'fiber': 4, 'serving': '1 cup cooked'},
    'chapati': {'calories': 120, 'protein': 3, 'carbs': 20, 'fat': 3, 'fiber': 2, 'serving': '1 piece'},
    'roti': {'calories': 120, 'protein': 3, 'carbs': 20, 'fat': 3, 'fiber': 2, 'serving': '1 piece'},
    'naan': {'calories': 262, 'protein': 9, 'carbs': 45, 'fat': 5, 'fiber': 2, 'serving': '1 piece'},
    'paratha': {'calories': 260, 'protein': 5, 'carbs': 36, 'fat': 10, 'fiber': 2, 'serving': '1 piece'},
    'dosa': {'calories': 120, 'protein': 3, 'carbs': 18, 'fat': 4, 'fiber': 1, 'serving': '1 piece'},
    'idli': {'calories': 39, 'protein': 2, 'carbs': 8, 'fat': 0, 'fiber': 1, 'serving': '1 piece'},
    'egg': {'calories': 72, 'protein': 6, 'carbs': 0, 'fat': 5, 'fiber': 0, 'serving': '1 large'},
    'boiled egg': {'calories': 78, 'protein': 6, 'carbs': 1, 'fat': 5, 'fiber': 0, 'serving': '1 large'},
    'omelette': {'calories': 154, 'protein': 11, 'carbs': 1, 'fat': 12, 'fiber': 0, 'serving': '2 eggs'},
    'banana': {'calories': 105, 'protein': 1, 'carbs': 27, 'fat': 0, 'fiber': 3, 'serving': '1 medium'},
    'apple': {'calories': 95, 'protein': 0, 'carbs': 25, 'fat': 0, 'fiber': 4, 'serving': '1 medium'},
    'orange': {'calories': 62, 'protein': 1, 'carbs': 15, 'fat': 0, 'fiber': 3, 'serving': '1 medium'},
    'mango': {'calories': 150, 'protein': 1, 'carbs': 35, 'fat': 1, 'fiber': 3, 'serving': '1 medium'},
    'grapes': {'calories': 104, 'protein': 1, 'carbs': 27, 'fat': 0, 'fiber': 1, 'serving': '1 cup'},
    'watermelon': {'calories': 86, 'protein': 2, 'carbs': 22, 'fat': 0, 'fiber': 1, 'serving': '2 cups diced'},
    'chicken breast': {'calories': 165, 'protein': 31, 'carbs': 0, 'fat': 4, 'fiber': 0, 'serving': '100g'},
    'chicken curry': {'calories': 250, 'protein': 25, 'carbs': 8, 'fat': 14, 'fiber': 1, 'serving': '1 cup'},
    'chicken biryani': {'calories': 400, 'protein': 20, 'carbs': 50, 'fat': 14, 'fiber': 2, 'serving': '1 plate'},
    'dal': {'calories': 180, 'protein': 12, 'carbs': 28, 'fat': 3, 'fiber': 8, 'serving': '1 cup'},
    'paneer': {'calories': 265, 'protein': 18, 'carbs': 4, 'fat': 20, 'fiber': 0, 'serving': '100g'},
    'curd': {'calories': 98, 'protein': 11, 'carbs': 4, 'fat': 5, 'fiber': 0, 'serving': '1 cup'},
    'yogurt': {'calories': 100, 'protein': 17, 'carbs': 6, 'fat': 1, 'fiber': 0, 'serving': '1 cup'},
    'milk': {'calories': 150, 'protein': 8, 'carbs': 12, 'fat': 8, 'fiber': 0, 'serving': '1 glass (250ml)'},
    'tea': {'calories': 30, 'protein': 0, 'carbs': 7, 'fat': 0, 'fiber': 0, 'serving': '1 cup'},
    'coffee': {'calories': 2, 'protein': 0, 'carbs': 0, 'fat': 0, 'fiber': 0, 'serving': '1 cup black'},
    'bread': {'calories': 79, 'protein': 3, 'carbs': 15, 'fat': 1, 'fiber': 1, 'serving': '1 slice'},
    'toast': {'calories': 79, 'protein': 3, 'carbs': 15, 'fat': 1, 'fiber': 1, 'serving': '1 slice'},
    'sandwich': {'calories': 300, 'protein': 12, 'carbs': 35, 'fat': 12, 'fiber': 3, 'serving': '1 sandwich'},
    'pizza': {'calories': 285, 'protein': 12, 'carbs': 36, 'fat': 10, 'fiber': 2, 'serving': '1 slice'},
    'burger': {'calories': 354, 'protein': 20, 'carbs': 29, 'fat': 17, 'fiber': 1, 'serving': '1 burger'},
    'pasta': {'calories': 220, 'protein': 8, 'carbs': 43, 'fat': 1, 'fiber': 3, 'serving': '1 cup cooked'},
    'cake': {'calories': 350, 'protein': 4, 'carbs': 50, 'fat': 15, 'fiber': 1, 'serving': '1 slice'},
    'samosa': {'calories': 262, 'protein': 4, 'carbs': 28, 'fat': 15, 'fiber': 2, 'serving': '1 piece'},
    'french fries': {'calories': 365, 'protein': 4, 'carbs': 48, 'fat': 17, 'fiber': 4, 'serving': 'medium serving'},
    'potato': {'calories': 161, 'protein': 4, 'carbs': 37, 'fat': 0, 'fiber': 4, 'serving': '1 medium'},
    'tomato': {'calories': 22, 'protein': 1, 'carbs': 5, 'fat': 0, 'fiber': 1, 'serving': '1 medium'},
    'broccoli': {'calories': 55, 'protein': 4, 'carbs': 11, 'fat': 1, 'fiber': 5, 'serving': '1 cup'},
    'spinach': {'calories': 23, 'protein': 3, 'carbs': 4, 'fat': 0, 'fiber': 2, 'serving': '1 cup cooked'},
    'salad': {'calories': 50, 'protein': 2, 'carbs': 8, 'fat': 1, 'fiber': 3, 'serving': '1 bowl'},
    'oats': {'calories': 154, 'protein': 5, 'carbs': 27, 'fat': 3, 'fiber': 4, 'serving': '1 cup cooked'},
    'cornflakes': {'calories': 100, 'protein': 2, 'carbs': 24, 'fat': 0, 'fiber': 1, 'serving': '1 cup'},
    'peanut butter': {'calories': 190, 'protein': 7, 'carbs': 7, 'fat': 16, 'fiber': 2, 'serving': '2 tbsp'},
    'almonds': {'calories': 164, 'protein': 6, 'carbs': 6, 'fat': 14, 'fiber': 4, 'serving': '1 oz (23 nuts)'},
    'ice cream': {'calories': 207, 'protein': 4, 'carbs': 23, 'fat': 11, 'fiber': 1, 'serving': '1 cup'},
    'chocolate': {'calories': 155, 'protein': 2, 'carbs': 17, 'fat': 9, 'fiber': 1, 'serving': '1 bar (28g)'},
    'biscuit': {'calories': 70, 'protein': 1, 'carbs': 10, 'fat': 3, 'fiber': 0, 'serving': '1 piece'},
    'cookie': {'calories': 70, 'protein': 1, 'carbs': 10, 'fat': 3, 'fiber': 0, 'serving': '1 piece'},
}


# A number, maybe a portion word, then the food: "2 idli", "3 slices of pizza"
SIMPLE_FOOD = re.compile(
    r'^(?:(\d+(?:\.\d+)?|an?|one|two|three|four|half)\s+)?'
    r'(?:(?:cups?|packets?|packs?|plates?|pieces?|slices?|bowls?|glass(?:es)?|bars?)\s+(?:of\s+)?)?(.+)$')
NUMBER_WORDS = {'a': 1, 'an': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'half': 0.5}


def known_food(description):
    """Only an exact name counts. "Steak" holds "tea", and "idli with sambar" is more than idli."""
    match = SIMPLE_FOOD.match(description.lower().strip(' .'))
    if not match:
        return None
    count, name = match.groups()
    names = [name, re.sub(r's$', '', name), re.sub(r'es$', '', name)]
    key = next((n for n in names if n in COMMON_FOODS), None)
    if not key:
        return None
    count = NUMBER_WORDS.get(count) or float(count or 1)
    values = COMMON_FOODS[key]
    food = {'name': key.capitalize(), 'amount': f"{count:g} x {values['serving']}"}
    food['calories'] = round(values['calories'] * count)
    for nutrient in ('protein', 'carbs', 'fat', 'fiber'):
        food[nutrient] = round(values.get(nutrient, 0) * count, 1)
    return food


def ai_foods(description, image):
    from nutriscan.ai_service import AiUnavailable, ask_ai_json, clean_food
    what = 'in this photo of a meal' if image else 'in this meal, as the person described it'
    data = ask_ai_json(f"""List the foods {what}, with the nutrition of the portion eaten.
{f'The person says: "{description}"' if description else ''}

Rules:
- One entry for each separate food or dish. Keep a mixed dish, such as biryani, as one.
- Use the amounts given. If there are none, take one normal portion for one person.
- "amount" is short, such as "2 pieces" or "1 bowl, 200 g".
- "ingredients" are the usual main ingredients, naming any milk, nuts, egg, wheat, soy, fish or sesame.
- If there is no food, return an empty list.

Return only JSON:
{{"items": [{{"name": "", "amount": "", "calories": 0, "protein": 0, "carbs": 0, "fat": 0, "fiber": 0, "ingredients": [""]}}]}}""",
                       image=image, max_tokens=1500, temperature=0.2)
    items = data.get('items') if isinstance(data, dict) else data
    items = [clean_food(i) for i in (items if isinstance(items, list) else [])][:12]
    items = [i for i in items if i]
    if not items:
        raise AiUnavailable('No food was found there. Try describing it in a few words.', 422)
    return items


@api_view(['POST'])
def estimate_nutrition(request):
    """Turns words or a photo into foods that the person checks before they are saved."""
    from nutriscan.ai_service import (
        AiUnavailable, count_ai_use, food_text, parse_usda_food, sanitize_user_input, search_usda)
    from nutriscan.food_safety import warnings_for
    from nutriscan.person import Person

    description = sanitize_user_input(request.data.get('description', ''))
    image = request.data.get('image') or None
    if image and not re.match(r'^data:image/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$', str(image)):
        return Response({'error': "This picture can't be read."}, status=status.HTTP_400_BAD_REQUEST)
    if not description and not image:
        return Response({'error': 'description is required'}, status=status.HTTP_400_BAD_REQUEST)

    food = None if image else known_food(description)
    if food:
        items, source = [food], 'local'
    else:
        try:
            count_ai_use(request.user, 'photo' if image else 'estimate')
            items, source = ai_foods(description, image), 'ai_estimate'
        except AiUnavailable as error:
            found = None if image or error.status == 422 else search_usda(description.lower())
            if not found:
                return Response({'error': str(error)}, status=error.status)
            usda = parse_usda_food(found[0])
            items = [{**usda, 'name': usda['food_name'].capitalize(), 'amount': usda['serving']}]
            source = 'usda'

    person = Person(request.user)
    for item in items:
        item['warnings'] = warnings_for(food_text(item), person.allergies, person.restrictions)
    return Response({'items': items, 'source': source})


@api_view(['GET'])
def recent_foods(request):
    """What the person ate lately, once each, to log it again with one tap."""
    seen, foods = set(), []
    for log in NutritionLog.objects.filter(user=request.user).order_by('-id')[:60]:
        if log.food_name.lower() not in seen:
            seen.add(log.food_name.lower())
            foods.append(NutritionLogSerializer(log).data)
    return Response(foods[:8])


@api_view(['GET'])
def daily_targets(request):
    from nutriscan.person import Person
    person = Person(request.user)
    cal = person.calorie_target
    return Response({
        'calories': cal,
        'protein': round(cal * 0.3 / 4),
        'carbs': round(cal * 0.4 / 4),
        'fat': round(cal * 0.3 / 9),
        'fiber': 30,
        'is_personal': person.profile.daily_calorie_target is not None,
    })
