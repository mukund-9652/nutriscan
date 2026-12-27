from django.conf import settings as django_settings
from django.contrib.auth import authenticate, login, logout
from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from datetime import timedelta
from django.utils import timezone
from .models import UserProfile, Allergy, DietaryRestriction, DrinkLog
from .serializers import (
    RegisterSerializer, UserProfileSerializer,
    AllergySerializer, DietaryRestrictionSerializer, DrinkLogSerializer
)


@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    login(request, user)
    return Response({'message': 'Registered successfully', 'username': user.username}, status=status.HTTP_201_CREATED)


from django.core.cache import cache as django_cache

@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    username = request.data.get('username', '')
    password = request.data.get('password', '')

    cache_key = f'login_attempts_{username}'
    attempts = django_cache.get(cache_key, 0)
    max_attempts = getattr(django_settings, 'LOGIN_RATE_LIMIT', 5)
    if attempts >= max_attempts:
        return Response({'error': 'Too many login attempts. Try again in 5 minutes.'},
                        status=status.HTTP_429_TOO_MANY_REQUESTS)

    user = authenticate(request, username=username, password=password)
    if user:
        django_cache.delete(cache_key)
        login(request, user)
        return Response({'message': 'Login successful', 'username': user.username})
    django_cache.set(cache_key, attempts + 1, 300)
    return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
def logout_view(request):
    logout(request)
    return Response({'message': 'Logged out'})


@api_view(['GET'])
def me_view(request):
    return Response({'username': request.user.username, 'email': request.user.email})


@api_view(['GET', 'PUT'])
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'GET':
        return Response(UserProfileSerializer(profile).data)
    serializer = UserProfileSerializer(profile, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)


class AllergyListCreate(generics.ListCreateAPIView):
    serializer_class = AllergySerializer

    def get_queryset(self):
        return Allergy.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class AllergyDelete(generics.DestroyAPIView):
    serializer_class = AllergySerializer

    def get_queryset(self):
        return Allergy.objects.filter(user=self.request.user)


class RestrictionListCreate(generics.ListCreateAPIView):
    serializer_class = DietaryRestrictionSerializer

    def get_queryset(self):
        return DietaryRestriction.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class RestrictionDelete(generics.DestroyAPIView):
    serializer_class = DietaryRestrictionSerializer

    def get_queryset(self):
        return DietaryRestriction.objects.filter(user=self.request.user)


@api_view(['GET', 'POST'])
def drink_log_view(request):
    if request.method == 'GET':
        logs = DrinkLog.objects.filter(user=request.user)[:20]
        return Response(DrinkLogSerializer(logs, many=True).data)
    serializer = DrinkLogSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save(user=request.user)
    from dashboard.views import log_activity
    log_activity(request.user, 'drink_logged', f"{serializer.data['quantity']}x {serializer.data['drink_type']}")
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def recovery_tips(request):
    cutoff = timezone.now() - timedelta(hours=24)
    recent = DrinkLog.objects.filter(user=request.user, logged_at__gte=cutoff)
    if not recent.exists():
        return Response({'active': False, 'tips': []})

    total_drinks = sum(d.quantity for d in recent)
    drink_types = list(recent.values_list('drink_type', flat=True).distinct())
    hours_since = (timezone.now() - recent.first().logged_at).total_seconds() / 3600

    profile = UserProfile.objects.filter(user=request.user).first()
    bmi = profile.bmi if profile else None
    weight = profile.weight_kg if profile else None
    health = []
    if profile:
        if profile.has_diabetes: health.append(f'diabetes ({profile.diabetes_type or "unspecified"})')
        if profile.has_hypertension: health.append('hypertension')
        if profile.has_cholesterol: health.append('high cholesterol')
        if profile.smokes: health.append(f'smoker ({profile.smoking_frequency or "unknown frequency"})')

    # Try AI-powered tips
    import json, requests
    from django.conf import settings
    from nutriscan.ai_service import call_cloudflare_ai_json
    drink_summary = ', '.join(f"{d.quantity}x {d.get_drink_type_display()}" for d in recent)
    prompt = f"""You are a health recovery advisor. A user drank alcohol recently. Give personalized recovery tips as JSON.

User info:
- BMI: {bmi or 'unknown'}
- Weight: {weight or 'unknown'} kg
- Health conditions: {', '.join(health) or 'None'}
- Drinks in last 24h: {drink_summary} (total: {total_drinks} drinks)
- Hours since last drink: {round(hours_since, 1)}
- Drink types: {', '.join(drink_types)}

Give 5-7 practical, specific tips personalized to their body and health. For diabetics, warn about blood sugar. For hypertension, warn about blood pressure. Consider their BMI and weight for hydration needs.

Return ONLY valid JSON, no other text:
[
  {{"icon": "emoji", "title": "short title", "detail": "1-2 sentence actionable tip", "priority": "high|medium|low"}}
]"""

    ai_tips = None
    if settings.AI_PROVIDER == 'cloudflare' and settings.CLOUDFLARE_API_TOKEN:
        ai_tips = call_cloudflare_ai_json(prompt)
    else:
        try:
            resp = requests.post(
                f"{settings.OLLAMA_URL}/api/generate",
                json={'model': settings.OLLAMA_MODEL, 'prompt': prompt, 'stream': False, 'format': 'json'},
                timeout=30,
            )
            if resp.status_code == 200:
                ai_tips = json.loads(resp.json().get('response', '[]'))
        except Exception:
            pass

    if isinstance(ai_tips, list) and len(ai_tips) > 0:
        return Response({
            'active': True, 'total_drinks': total_drinks,
            'hours_since_last': round(hours_since, 1),
            'drink_types': drink_types, 'tips': ai_tips, 'ai_powered': True,
            'disclaimer': 'AI-generated wellness tips. Not medical advice.',
        })

    # Fallback: basic hardcoded tips
    water_glasses = max(2, total_drinks * 2)
    tips = [
        {'icon': '💧', 'title': 'Hydrate', 'detail': f'Drink at least {water_glasses} glasses of water. Alcohol dehydrates your body.', 'priority': 'high'},
        {'icon': '🥬', 'title': 'Support Your Liver', 'detail': 'Eat broccoli, kale, garlic, or turmeric to aid liver recovery.', 'priority': 'medium'},
        {'icon': '🥚', 'title': 'B-Vitamins & Protein', 'detail': 'Eggs, lean meat, or legumes replenish B-vitamins depleted by alcohol.', 'priority': 'medium'},
        {'icon': '🍲', 'title': 'Eat a Light Meal', 'detail': 'Soup, oatmeal, or toast with honey — easy on the stomach.', 'priority': 'low'},
        {'icon': '☕', 'title': 'Limit Caffeine', 'detail': 'Coffee dehydrates further. Have just one cup with plenty of water.', 'priority': 'low'},
    ]

    return Response({
        'active': True, 'total_drinks': total_drinks,
        'hours_since_last': round(hours_since, 1),
        'drink_types': drink_types, 'tips': tips, 'ai_powered': False,
    })
