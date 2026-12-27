from datetime import date, timedelta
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
