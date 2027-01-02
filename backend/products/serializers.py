from rest_framework import serializers
from nutriscan.ai_service import number
from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    serving_grams = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ['id', 'barcode', 'name', 'brand', 'image_url', 'serving_size',
                  'calories', 'protein', 'carbs', 'fat', 'fiber', 'sugar', 'sodium',
                  'allergens', 'source', 'serving_grams']

    def get_serving_grams(self, obj):
        raw = obj.raw_data if isinstance(obj.raw_data, dict) else {}
        return number(raw.get('serving_quantity'), 2000) or None
