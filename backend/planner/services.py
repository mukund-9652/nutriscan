import json
import requests
from django.conf import settings
from nutriscan.ai_service import call_cloudflare_ai_json


def _build_meal_plan_prompt(user_profile, pantry_items, allergies, restrictions):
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

    return f"""You are a nutrition expert. Create a 7-day meal plan as valid JSON.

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


def generate_meal_plan_with_ollama(user_profile, pantry_items, allergies, restrictions):
    prompt = _build_meal_plan_prompt(user_profile, pantry_items, allergies, restrictions)

    if settings.AI_PROVIDER == 'cloudflare' and settings.CLOUDFLARE_API_TOKEN:
        plan_data = call_cloudflare_ai_json(prompt, max_tokens=4096)
        if plan_data and 'days' in plan_data:
            return plan_data, None
        return None, "AI returned invalid meal plan. Please try again."

    # Ollama fallback for local dev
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
        return None, f"Could not connect to AI service: {e}"
    except json.JSONDecodeError:
        return None, "AI returned invalid JSON. Please try again."
