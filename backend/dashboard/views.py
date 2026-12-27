import json
import requests
from datetime import date, timedelta
from django.conf import settings
from django.db.models import Sum
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from accounts.models import UserProfile
from .models import NutritionLog, ActivityLog
from .serializers import NutritionLogSerializer


def log_activity(user, action, detail=''):
    ActivityLog.objects.create(user=user, action=action, detail=detail)


@api_view(['POST'])
def log_nutrition(request):
    serializer = NutritionLogSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save(user=request.user)
    log_activity(request.user, 'meal_logged', f"{serializer.data.get('food_name')} ({serializer.data.get('calories')} kcal)")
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
    today = date.today()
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
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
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


@api_view(['POST'])
def estimate_nutrition(request):
    from .models import NutritionCache
    from nutriscan.ai_service import search_usda, parse_usda_food, call_cloudflare_ai_json, sanitize_user_input

    description = sanitize_user_input(request.data.get('description', ''))
    if not description:
        return Response({'error': 'description is required'}, status=status.HTTP_400_BAD_REQUEST)

    desc_lower = description.lower()
    multiplier = 1
    for word in desc_lower.split():
        try:
            multiplier = int(word)
            break
        except ValueError:
            pass

    # Layer 1: Local common foods dictionary
    for key, vals in COMMON_FOODS.items():
        if key in desc_lower:
            return Response({
                'food_name': description,
                'calories': round(vals['calories'] * multiplier),
                'protein': round(vals['protein'] * multiplier, 1),
                'carbs': round(vals['carbs'] * multiplier, 1),
                'fat': round(vals['fat'] * multiplier, 1),
                'fiber': round(vals.get('fiber', 0) * multiplier, 1),
                'serving': vals['serving'],
                'source': 'local',
            })

    # Layer 2: Check DB cache
    cache_key = desc_lower.strip()
    cached = NutritionCache.objects.filter(query=cache_key).first()
    if cached:
        return Response({
            'food_name': cached.food_name,
            'calories': round(cached.calories * multiplier),
            'protein': round(cached.protein * multiplier, 1),
            'carbs': round(cached.carbs * multiplier, 1),
            'fat': round(cached.fat * multiplier, 1),
            'fiber': round(cached.fiber * multiplier, 1),
            'serving': cached.serving,
            'source': cached.source,
        })

    # Layer 3: USDA FoodData Central API
    usda_results = search_usda(desc_lower)
    if usda_results:
        parsed = parse_usda_food(usda_results[0])
        NutritionCache.objects.create(
            query=cache_key,
            food_name=parsed['food_name'],
            calories=parsed['calories'],
            protein=parsed['protein'],
            carbs=parsed['carbs'],
            fat=parsed['fat'],
            fiber=parsed['fiber'],
            serving=parsed['serving'],
            source='usda',
        )
        return Response({
            'food_name': description,
            'calories': round(parsed['calories'] * multiplier),
            'protein': round(parsed['protein'] * multiplier, 1),
            'carbs': round(parsed['carbs'] * multiplier, 1),
            'fat': round(parsed['fat'] * multiplier, 1),
            'fiber': round(parsed['fiber'] * multiplier, 1),
            'serving': parsed['serving'],
            'source': 'usda',
        })

    # Layer 4: AI fallback (Ollama for dev, Cloudflare for prod)
    if settings.AI_PROVIDER == 'cloudflare' and settings.CLOUDFLARE_API_TOKEN:
        prompt = f"""Estimate the nutritional content of this food: "{description}"
Return ONLY valid JSON: {{"food_name": "name", "calories": number, "protein": number, "carbs": number, "fat": number, "fiber": number, "serving": "serving size"}}
Be realistic. Use standard serving sizes. If a quantity is mentioned, multiply accordingly."""
        data = call_cloudflare_ai_json(prompt)
        if data and 'calories' in data:
            data['source'] = 'ai_estimate'
            data['disclaimer'] = 'AI-estimated values. May not be accurate.'
            return Response(data)
    else:
        try:
            prompt = f"""Estimate the nutritional content of this food: "{description}"
Return ONLY valid JSON: {{"food_name": "name", "calories": number, "protein": number, "carbs": number, "fat": number, "fiber": number, "serving": "serving size"}}
Be realistic. If a quantity is mentioned, multiply accordingly."""
            resp = requests.post(
                f"{settings.OLLAMA_URL}/api/generate",
                json={'model': settings.OLLAMA_MODEL, 'prompt': prompt, 'stream': False, 'format': 'json'},
                timeout=20,
            )
            if resp.status_code == 200:
                data = json.loads(resp.json().get('response', '{}'))
                if 'calories' in data:
                    data['source'] = 'ai_estimate'
                    data['disclaimer'] = 'AI-estimated values. May not be accurate.'
                    return Response(data)
        except Exception:
            pass

    return Response({
        'food_name': description,
        'calories': 0, 'protein': 0, 'carbs': 0, 'fat': 0, 'fiber': 0,
        'source': 'unknown',
        'message': 'Could not estimate. Please enter values manually.',
    })


@api_view(['GET'])
def daily_targets(request):
    profile = UserProfile.objects.filter(user=request.user).first()
    cal = profile.daily_calorie_target if profile else 2000
    return Response({
        'calories': cal,
        'protein': round(cal * 0.3 / 4),
        'carbs': round(cal * 0.4 / 4),
        'fat': round(cal * 0.3 / 9),
        'fiber': 30,
    })
