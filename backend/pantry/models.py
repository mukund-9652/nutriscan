from django.db import models
from django.contrib.auth.models import User


CATEGORY_CHOICES = [
    ('fruit', 'Fruits'),
    ('vegetable', 'Vegetables'),
    ('dairy', 'Dairy'),
    ('milk', 'Milk & Yogurt'),
    ('protein', 'Meat & Protein'),
    ('poultry', 'Poultry'),
    ('seafood', 'Seafood'),
    ('eggs', 'Eggs'),
    ('grain', 'Grains & Cereals'),
    ('bread', 'Bread & Bakery'),
    ('nuts', 'Nuts & Seeds'),
    ('oil', 'Oils & Fats'),
    ('spices', 'Spices & Herbs'),
    ('condiments', 'Condiments & Sauces'),
    ('snacks', 'Snacks'),
    ('sweets', 'Sweets & Chocolate'),
    ('beverages', 'Beverages'),
    ('frozen', 'Frozen'),
    ('canned', 'Canned Goods'),
    ('produce', 'Other Produce'),
    ('other', 'Other'),
]


class PantryItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pantry_items')
    product = models.ForeignKey('products.Product', on_delete=models.SET_NULL, null=True, blank=True)
    custom_name = models.CharField(max_length=200, blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    quantity = models.FloatField(default=1)
    unit = models.CharField(max_length=30, default='item')
    expiry_date = models.DateField(null=True, blank=True)
    added_date = models.DateTimeField(auto_now_add=True)

    @property
    def name(self):
        if self.product:
            return self.product.name
        return self.custom_name

    def __str__(self):
        return f"{self.name} ({self.quantity} {self.unit})"
