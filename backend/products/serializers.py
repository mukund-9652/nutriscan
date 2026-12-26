from rest_framework import serializers
from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'barcode', 'name', 'brand', 'image_url', 'serving_size',
                  'calories', 'protein', 'carbs', 'fat', 'fiber', 'sugar', 'sodium',
                  'allergens', 'source']
