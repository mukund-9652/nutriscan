import requests
from nutriscan.ai_service import number
from nutriscan.food_safety import allergens_in, diets_broken_by, label
from nutriscan.person import Person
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
                'name': p.get('product_name') or p.get('product_name_en') or 'Unnamed product',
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


# Open Food Facts names for our allergens
ALLERGEN_TAGS = {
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


def _tags(raw, name):
    return {str(tag).split(':')[-1].lower() for tag in raw.get(name) or []}


def get_personal_verdict(product, user):
    """Fixed rules only. avoid: breaks an allergy or diet. caution: fine now and then. unknown: not enough on file."""
    person = Person(user)
    raw = product.raw_data if isinstance(product.raw_data, dict) else {}
    avoid, caution, unsure, good = [], [], [], []

    ingredients = raw.get('ingredients_text_en') or raw.get('ingredients_text') or ''
    allergens = {str(a).lower() for a in product.allergens or []}
    traces = _tags(raw, 'traces_tags')
    described = f'{product.name} , {ingredients}'

    named = allergens_in(described, person.allergies)
    for allergy in person.allergies:
        tags = ALLERGEN_TAGS.get(allergy, {allergy})
        if tags & allergens or allergy in named:
            avoid.append(f'Contains {label(allergy)}. You are allergic to it.')
        elif tags & traces:
            avoid.append(f'May contain traces of {label(allergy)}. You are allergic to it.')
    if person.allergies and not allergens and not ingredients:
        unsure.append('No allergen list on file for this product. Read the pack.')

    broken = diets_broken_by(described, person.restrictions)
    analysis = _tags(raw, 'ingredients_analysis_tags')
    for diet in person.restrictions:
        if diet in ('diabetic', 'keto'):
            continue
        tag_says_no = {'vegan': 'non-vegan', 'vegetarian': 'non-vegetarian'}.get(diet) in analysis
        tag_says_no = tag_says_no or (diet == 'lactose_free' and allergens & ALLERGEN_TAGS['milk'])
        tag_says_no = tag_says_no or (diet == 'gluten_free' and allergens & ALLERGEN_TAGS['wheat'])
        if diet in broken:
            avoid.append(f'Not {label(diet)}: it contains {broken[diet]}.')
        elif tag_says_no:
            avoid.append(f'Not {label(diet)}.')
        elif diet not in analysis and not ingredients:
            unsure.append(f"Can't confirm it is {label(diet)}. Read the pack.")
        elif diet in ('halal', 'kosher') and diet not in _tags(raw, 'labels_tags'):
            unsure.append(f'No {diet} label on file. Check the pack.')
    if 'keto' in person.restrictions and product.carbs > 10:
        avoid.append(f'Not keto: {product.carbs:g} g of carbs in 100 g.')

    # "High" follows the front-of-pack limits of the UK, for 100 g. Drinks have half the limit.
    half = 0.5 if 'beverages' in _tags(raw, 'categories_tags') else 1
    saturated = number((raw.get('nutriments') or {}).get('saturated-fat_100g'), 100)
    salt = round(product.sodium * 2.5, 1)
    profile = person.profile
    diabetic = profile.has_diabetes or 'diabetic' in person.restrictions
    if product.sugar > (10 if diabetic else 22.5) * half:
        caution.append(f"{product.sugar:g} g of sugar in 100 g{', which matters with diabetes' if diabetic else ''}.")
    if salt > (0.9 if profile.has_hypertension else 1.5) * half:
        caution.append(f"{salt:g} g of salt in 100 g{', which matters with high blood pressure' if profile.has_hypertension else ''}.")
    if saturated > (3 if profile.has_cholesterol else 5) * half:
        caution.append(f"{saturated:g} g of saturated fat in 100 g{', which matters with high cholesterol' if profile.has_cholesterol else ''}.")
    elif product.fat > 17.5 * half:
        caution.append(f'{product.fat:g} g of fat in 100 g.')
    if profile.goal == 'lose' and product.calories > 400 * half:
        caution.append(f'{product.calories:.0f} kcal in 100 g, so a small portion goes a long way.')

    if not any([product.calories, product.protein, product.carbs, product.fat]):
        unsure.append('No nutrition values on file.')
    else:
        if product.protein > 10:
            good.append(f'{product.protein:g} g of protein in 100 g')
        if product.fiber > 5:
            good.append(f'{product.fiber:g} g of fibre in 100 g')
        if product.sugar < 5 * half:
            good.append('Low in sugar')

    verdict = 'avoid' if avoid else 'unknown' if unsure else 'caution' if caution else 'ok'
    return {'verdict': verdict, 'warnings': avoid + unsure + caution, 'good_points': good}
