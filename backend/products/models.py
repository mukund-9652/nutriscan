from django.db import models


class Product(models.Model):
    barcode = models.CharField(max_length=50, unique=True, db_index=True)
    name = models.CharField(max_length=300)
    brand = models.CharField(max_length=200, blank=True)
    image_url = models.URLField(blank=True)
    serving_size = models.CharField(max_length=100, blank=True)
    calories = models.FloatField(default=0)
    protein = models.FloatField(default=0)
    carbs = models.FloatField(default=0)
    fat = models.FloatField(default=0)
    fiber = models.FloatField(default=0)
    sugar = models.FloatField(default=0)
    sodium = models.FloatField(default=0)
    allergens = models.JSONField(default=list, blank=True)
    source = models.CharField(max_length=20, default='openfoodfacts')
    raw_data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.barcode})"
