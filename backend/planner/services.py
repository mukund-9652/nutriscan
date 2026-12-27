import json
import requests
from django.conf import settings


def generate_meal_plan_with_ollama(user_profile, pantry_items, allergies, restrictions):
    pantry_list = ', '.join(pantry_items) if pantry_items else 'No items in pantry'
    allergy_list = ', '.join(allergies) if allergies else 'None'
    restriction_list = ', '.join(restrictions) if restrictions else 'None'

    goal_text = {
        'lose': 'lose weight (calorie deficit)',
        'gain': 'gain muscle (calorie surplus)',
        'maintain': 'maintain current weight',
    }.get(user_profile.get('goal', 'maintain'), 'maintain current weight')

    calorie_target = user_profile.get('daily_calorie_target', 2000)
    health_list = ', '.join(user_profile.get('health_conditions', [])) or 'None'
    meal_pref = user_profile.get('meal_preference', '') or 'None specified'

    prompt = f"""You are a nutrition expert. Create a 7-day meal plan as valid JSON.

User Profile:
- Daily calorie target: {calorie_target} kcal
- Goal: {goal_text}
- Allergies: {allergy_list}
- Dietary restrictions: {restriction_list}
- Health conditions: {health_list}
- Meal preferences: {meal_pref}

Available pantry items: {pantry_list}

Rules:
- NEVER include foods containing the user's allergens
- Respect all dietary restrictions strictly
- If diabetic: low glycemic index foods, limit sugar and refined carbs, balanced meals with fiber
- If hypertension: low sodium, emphasize potassium-rich foods, limit processed foods
- If high cholesterol: limit saturated fat, include omega-3 rich foods, high fiber
- If smoker: include vitamin C rich foods, antioxidants, cruciferous vegetables
- If drinks alcohol: include B-vitamin rich foods, liver-supporting foods
- Respect meal preferences when possible
- Prioritize using pantry items when possible
- Each meal should have a name and estimated calories

Return ONLY valid JSON in this exact format, no other text:
{{
  "days": [
    {{
      "day": 0,
      "breakfast": [{{"name": "meal name", "calories": 300, "ingredients": ["item1", "item2"]}}],
      "lunch": [{{"name": "meal name", "calories": 500, "ingredients": ["item1"]}}],
      "dinner": [{{"name": "meal name", "calories": 600, "ingredients": ["item1"]}}],
      "snacks": [{{"name": "snack name", "calories": 150, "ingredients": ["item1"]}}]
    }}
  ],
  "grocery_list": [
    {{"name": "item", "quantity": "1", "unit": "kg", "category": "produce"}}
  ]
}}"""

    try:
        resp = requests.post(
            f"{settings.OLLAMA_URL}/api/generate",
            json={
                'model': settings.OLLAMA_MODEL,
                'prompt': prompt,
                'stream': False,
                'format': 'json',
            },
            timeout=120,
        )
        if resp.status_code != 200:
            return None, f"Ollama returned status {resp.status_code}"

        response_text = resp.json().get('response', '')
        plan_data = json.loads(response_text)
        return plan_data, None
    except requests.RequestException as e:
        return None, f"Could not connect to Ollama: {e}"
    except json.JSONDecodeError:
        return None, "Ollama returned invalid JSON"
