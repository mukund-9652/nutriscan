from rest_framework import serializers
from .models import PantryItem


class PantryItemSerializer(serializers.ModelSerializer):
    name = serializers.CharField(read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True, default=None)

    class Meta:
        model = PantryItem
        fields = ['id', 'product', 'custom_name', 'name', 'product_name',
                  'category', 'quantity', 'unit', 'expiry_date', 'added_date']
        read_only_fields = ['id', 'added_date']
