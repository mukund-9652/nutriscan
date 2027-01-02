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


def _ai_recovery_tips(person, drinks, hours_since):
    from nutriscan.ai_service import ask_ai_json
    data = ask_ai_json(f"""Someone drank {drinks} about {round(hours_since)} hours ago. Give 4 short tips for food, drink and rest now.

About them:
{person.describe()}

Rules:
- Practical and specific. Plain words, no jokes, no blame.
- Never mention medicine, supplements, driving, or how much is safe to drink.

Return only JSON: {{"tips": [{{"icon": "one emoji", "title": "at most 4 words", "detail": "one sentence"}}]}}""",
                       max_tokens=600)
    tips = data.get('tips') if isinstance(data, dict) else data
    return [{'icon': str(t.get('icon') or '')[:8], 'title': str(t['title'])[:60], 'detail': str(t['detail'])[:240]}
            for t in (tips if isinstance(tips, list) else [])
            if isinstance(t, dict) and t.get('title') and t.get('detail')][:5]


@api_view(['GET'])
def recovery_tips(request):
    from nutriscan.ai_service import AiUnavailable, count_ai_use
    from nutriscan.food_safety import is_safe
    from nutriscan.person import Person

    cutoff = timezone.now() - timedelta(hours=24)
    recent = list(DrinkLog.objects.filter(user=request.user, logged_at__gte=cutoff))
    if not recent:
        return Response({'active': False, 'tips': []})

    total_drinks = sum(d.quantity for d in recent)
    hours_since = (timezone.now() - recent[0].logged_at).total_seconds() / 3600
    person = Person(request.user)

    # One answer for each new drink, not for each visit
    cache_key = f'recovery_{request.user.pk}_{recent[0].pk}'
    tips = django_cache.get(cache_key)
    if tips is None:
        drinks = ', '.join(f'{d.quantity} {d.get_drink_type_display()}' for d in recent)
        try:
            count_ai_use(request.user, 'recovery')
            tips = _ai_recovery_tips(person, drinks, hours_since)
        except AiUnavailable:
            tips = []
        django_cache.set(cache_key, tips, 86400 if tips else 600)

    ai_powered = bool(tips)
    tips = (tips or []) + ([] if ai_powered else [
        {'icon': '💧', 'title': 'Drink water', 'detail': 'A glass now and one before bed. Alcohol dries you out.'},
        {'icon': '🍌', 'title': 'Eat something light', 'detail': 'A banana, soup or rice is easy on the stomach.'},
        {'icon': '🥚', 'title': 'Protein in the morning', 'detail': 'Eggs or lentils keep you going for longer.'},
        {'icon': '😴', 'title': 'Sleep in', 'detail': 'Sleep after drinking is lighter, so give yourself more of it.'},
    ])
    tips = [t for t in tips if is_safe(f"{t['title']} {t['detail']}", person.allergies, person.restrictions)]
    return Response({
        'active': True, 'total_drinks': total_drinks, 'hours_since_last': round(hours_since, 1),
        'tips': tips, 'ai_powered': ai_powered,
    })
