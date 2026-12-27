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
    'chapati': {'calories': 120, 'protein': 3, 'carbs': 20, 'fat': 3, 'fiber': 2, 'serving': '1 piece'},
    'egg': {'calories': 72, 'protein': 6, 'carbs': 0, 'fat': 5, 'fiber': 0, 'serving': '1 large'},
    'banana': {'calories': 105, 'protein': 1, 'carbs': 27, 'fat': 0, 'fiber': 3, 'serving': '1 medium'},
    'apple': {'calories': 95, 'protein': 0, 'carbs': 25, 'fat': 0, 'fiber': 4, 'serving': '1 medium'},
    'chicken breast': {'calories': 165, 'protein': 31, 'carbs': 0, 'fat': 4, 'fiber': 0, 'serving': '100g'},
    'milk': {'calories': 150, 'protein': 8, 'carbs': 12, 'fat': 8, 'fiber': 0, 'serving': '1 glass (250ml)'},
    'bread': {'calories': 79, 'protein': 3, 'carbs': 15, 'fat': 1, 'fiber': 1, 'serving': '1 slice'},
    'cake': {'calories': 350, 'protein': 4, 'carbs': 50, 'fat': 15, 'fiber': 1, 'serving': '1 slice'},
}


@api_view(['POST'])
def estimate_nutrition(request):
    description = request.data.get('description', '').strip()
    if not description:
        return Response({'error': 'description is required'}, status=status.HTTP_400_BAD_REQUEST)

    # Try local lookup first
    desc_lower = description.lower()
    multiplier = 1
    for word in desc_lower.split():
        try:
            multiplier = int(word)
            break
        except ValueError:
            pass

    for key, vals in COMMON_FOODS.items():
        if key in desc_lower:
            return Response({
                'food_name': description,
                'calories': vals['calories'] * multiplier,
                'protein': vals['protein'] * multiplier,
                'carbs': vals['carbs'] * multiplier,
                'fat': vals['fat'] * multiplier,
                'fiber': vals.get('fiber', 0) * multiplier,
                'serving': vals['serving'],
                'source': 'local',
            })

    # Fall back to Ollama AI
    prompt = f"""Estimate the nutritional content of this food: "{description}"

Return ONLY valid JSON, no other text:
{{"food_name": "cleaned name", "calories": number, "protein": number, "carbs": number, "fat": number, "fiber": number, "serving": "serving size description"}}

Be realistic. Use standard serving sizes. If a quantity is mentioned (e.g. "2 cakes"), multiply accordingly."""

    try:
        resp = requests.post(
            f"{settings.OLLAMA_URL}/api/generate",
            json={'model': settings.OLLAMA_MODEL, 'prompt': prompt, 'stream': False, 'format': 'json'},
            timeout=20,
        )
        if resp.status_code == 200:
            data = json.loads(resp.json().get('response', '{}'))
            if 'calories' in data:
                data['source'] = 'ai'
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
