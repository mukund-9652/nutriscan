import requests
from .models import Product


def lookup_openfoodfacts(barcode):
    url = f"https://world.openfoodfacts.org/api/v2/product/{barcode}.json"
    try:
        resp = requests.get(url, headers={'User-Agent': 'NutriScan/1.0'}, timeout=10)
        if resp.status_code != 200:
            return None
        data = resp.json()
        if data.get('status') != 1:
            return None
        p = data['product']
        nutrients = p.get('nutriments', {})
        allergens_tags = p.get('allergens_tags', [])
        allergens = [t.replace('en:', '') for t in allergens_tags]

        product, _ = Product.objects.update_or_create(
            barcode=barcode,
            defaults={
                'name': p.get('product_name', 'Unknown'),
                'brand': p.get('brands', ''),
                'image_url': p.get('image_url', ''),
                'serving_size': p.get('serving_size', ''),
                'calories': nutrients.get('energy-kcal_100g', 0) or 0,
                'protein': nutrients.get('proteins_100g', 0) or 0,
                'carbs': nutrients.get('carbohydrates_100g', 0) or 0,
                'fat': nutrients.get('fat_100g', 0) or 0,
                'fiber': nutrients.get('fiber_100g', 0) or 0,
                'sugar': nutrients.get('sugars_100g', 0) or 0,
                'sodium': nutrients.get('sodium_100g', 0) or 0,
                'allergens': allergens,
                'source': 'openfoodfacts',
                'raw_data': p,
            }
        )
        return product
    except requests.RequestException:
        return None


def get_personal_verdict(product, user):
    warnings = []
    good_points = []

    user_allergens = set(user.allergies.values_list('allergen', flat=True))
    product_allergens = set(a.lower().replace(' ', '_') for a in product.allergens)

    allergen_map = {
        'peanuts': {'peanuts', 'peanut'},
        'tree_nuts': {'tree-nuts', 'nuts', 'tree_nuts'},
        'milk': {'milk', 'dairy', 'lactose'},
        'eggs': {'eggs', 'egg'},
        'wheat': {'wheat', 'gluten'},
        'soy': {'soy', 'soybeans', 'soya'},
        'fish': {'fish'},
        'shellfish': {'shellfish', 'crustaceans', 'molluscs'},
        'sesame': {'sesame', 'sesame-seeds'},
    }

    for user_allergy in user_allergens:
        matches = allergen_map.get(user_allergy, {user_allergy})
        if matches & product_allergens:
            warnings.append(f"ALLERGEN WARNING: Contains {user_allergy.replace('_', ' ')}")

    restrictions = set(user.restrictions.values_list('restriction', flat=True))

    if 'diabetic' in restrictions and product.sugar > 15:
        warnings.append(f"HIGH SUGAR: {product.sugar}g per 100g (diabetic concern)")
    if 'keto' in restrictions and product.carbs > 10:
        warnings.append(f"HIGH CARBS: {product.carbs}g per 100g (not keto-friendly)")
    if 'lactose_free' in restrictions and 'milk' in product_allergens:
        warnings.append("CONTAINS DAIRY: Not suitable for lactose-free diet")
    if 'gluten_free' in restrictions and ('wheat' in product_allergens or 'gluten' in product_allergens):
        warnings.append("CONTAINS GLUTEN: Not suitable for gluten-free diet")

    if product.protein > 10:
        good_points.append(f"Good protein source: {product.protein}g per 100g")
    if product.fiber > 5:
        good_points.append(f"High in fiber: {product.fiber}g per 100g")
    if product.sugar < 5:
        good_points.append("Low sugar")

    verdict = 'bad' if warnings else 'good'
    return {
        'verdict': verdict,
        'warnings': warnings,
        'good_points': good_points,
    }
