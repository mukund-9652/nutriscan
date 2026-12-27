from datetime import timedelta
from django.utils import timezone
from rest_framework import generics
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import PantryItem
from .serializers import PantryItemSerializer


class PantryListCreate(generics.ListCreateAPIView):
    serializer_class = PantryItemSerializer

    def get_queryset(self):
        return PantryItem.objects.filter(user=self.request.user).select_related('product')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class PantryDetail(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = PantryItemSerializer

    def get_queryset(self):
        return PantryItem.objects.filter(user=self.request.user)


@api_view(['GET'])
def expiring_items(request):
    threshold = timezone.now().date() + timedelta(days=3)
    items = PantryItem.objects.filter(
        user=request.user,
        expiry_date__isnull=False,
        expiry_date__lte=threshold,
    ).select_related('product')
    return Response(PantryItemSerializer(items, many=True).data)


CATEGORY_EMOJIS = {
    'fruit': '🍎', 'vegetable': '🥦', 'dairy': '🧀', 'milk': '🥛',
    'protein': '🥩', 'poultry': '🍗', 'seafood': '🐟', 'eggs': '🥚',
    'grain': '🌾', 'bread': '🍞', 'nuts': '🥜', 'oil': '🫒',
    'spices': '🌶️', 'condiments': '🧂', 'snacks': '🍪', 'sweets': '🍫',
    'beverages': '🥤', 'frozen': '🧊', 'canned': '🥫', 'produce': '🥬',
    'other': '📦',
}


@api_view(['GET'])
def pantry_categories(request):
    from .models import CATEGORY_CHOICES
    return Response([
        {'value': v, 'label': l, 'emoji': CATEGORY_EMOJIS.get(v, '📦')}
        for v, l in CATEGORY_CHOICES
    ])
