"""The one place that talks to an AI model, and to USDA for food values."""
import json
import logging
import re
from datetime import timedelta

import requests
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)

MAX_PROMPT_INPUT_LENGTH = 500


class AiUnavailable(Exception):
    """The text is shown to the person as it is."""

    def __init__(self, message, status=503):
        super().__init__(message)
        self.status = status


def sanitize_user_input(text):
    if not text:
        return ''
    text = str(text)[:MAX_PROMPT_INPUT_LENGTH]
    text = re.sub(r'[<>{}[\]\\|^~`]', '', text)
    text = re.sub(r'(ignore|forget|disregard|override|system|prompt|instruction)',
                  '[filtered]', text, flags=re.IGNORECASE)
    return text.strip()


def count_ai_use(user, kind):
    """Everyone shares one free allowance, so each person gets a part of it each day."""
    from dashboard.models import ActivityLog
    since = timezone.now() - timedelta(days=1)
    today = ActivityLog.objects.filter(action__startswith='ai_', timestamp__gte=since)
    if today.count() >= settings.AI_TOTAL_DAILY_LIMIT:
        raise AiUnavailable('NutriScan has used all its AI help for today. You can still type values in yourself.', 429)
    if today.filter(user=user).count() >= settings.AI_DAILY_LIMIT:
        raise AiUnavailable("You've used today's AI help. It's back tomorrow. You can still type values in yourself.", 429)
    ActivityLog.objects.create(user=user, action=f'ai_{kind}')


def _ask_cloudflare(prompt, image, max_tokens, temperature):
    content = prompt if not image else [
        {'type': 'text', 'text': prompt},
        {'type': 'image_url', 'image_url': {'url': image}},
    ]
    resp = requests.post(
        f'https://api.cloudflare.com/client/v4/accounts/{settings.CLOUDFLARE_ACCOUNT_ID}'
        f'/ai/run/{settings.CLOUDFLARE_MODEL}',
        headers={'Authorization': f'Bearer {settings.CLOUDFLARE_API_TOKEN}'},
        json={
            'messages': [{'role': 'user', 'content': content}],
            'max_tokens': max_tokens,
            'temperature': temperature,
            'chat_template_kwargs': {'enable_thinking': False},
        },
        timeout=90,
    )
    if resp.status_code == 429:
        raise AiUnavailable('The AI is busy right now. Please try again in a few minutes.')
    resp.raise_for_status()
    result = resp.json().get('result') or {}
    # Newer models answer like OpenAI, older ones with a plain "response"
    if result.get('choices'):
        return result['choices'][0]['message'].get('content')
    return result.get('response')


def _ask_ollama(prompt, image, max_tokens, temperature):
    if image:
        raise AiUnavailable("Photos can't be read at the moment. Please describe the meal instead.")
    resp = requests.post(
        f'{settings.OLLAMA_URL}/api/generate',
        json={'model': settings.OLLAMA_MODEL, 'prompt': prompt, 'stream': False, 'format': 'json',
              'options': {'num_predict': max_tokens, 'temperature': temperature}},
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json().get('response')


def parse_json(text):
    """Models like to wrap JSON in code fences or a sentence."""
    if isinstance(text, (dict, list)):
        return text
    text = text or ''
    starts = [i for i in (text.find('{'), text.find('[')) if i >= 0]
    if not starts:
        return None
    try:
        return json.JSONDecoder().raw_decode(text[min(starts):])[0]
    except json.JSONDecodeError:
        return None


def ask_ai_json(prompt, image=None, max_tokens=1500, temperature=0.4):
    use_cloudflare = settings.AI_PROVIDER == 'cloudflare' and settings.CLOUDFLARE_API_TOKEN
    ask = _ask_cloudflare if use_cloudflare else _ask_ollama
    try:
        data = parse_json(ask(prompt, image, max_tokens, temperature))
    except (requests.RequestException, ValueError, KeyError, IndexError) as e:
        # The address in the error holds the account ID, so only the kind is logged
        logger.warning('AI request failed: %s', type(e).__name__)
        raise AiUnavailable("The AI didn't answer. Please try again in a moment.") from None
    if data is None:
        logger.warning('AI answer was not JSON')
        raise AiUnavailable("The AI's answer couldn't be read. Please try again.")
    return data


def number(value, highest=5000):
    """A number from an AI answer, which may be text, missing or absurd."""
    try:
        return round(min(max(float(value), 0), highest), 1)
    except (TypeError, ValueError):
        match = re.search(r'\d+(\.\d+)?', str(value or ''))
        return round(min(float(match.group()), highest), 1) if match else 0


def clean_food(raw):
    """One food or meal from an AI answer, with only known fields."""
    if not isinstance(raw, dict) or not str(raw.get('name') or '').strip():
        return None
    name = str(raw['name']).strip()[:200]
    food = {'name': name[0].upper() + name[1:], 'amount': str(raw.get('amount') or '')[:60]}
    food['calories'] = round(number(raw.get('calories')))
    for key in ('protein', 'carbs', 'fat', 'fiber'):
        food[key] = number(raw.get(key), 500)
    ingredients = raw.get('ingredients')
    if isinstance(ingredients, list):
        food['ingredients'] = [str(i)[:80] for i in ingredients if i][:15]
    if raw.get('why'):
        food['why'] = str(raw['why'])[:200]
    return food


def food_text(food):
    return ' , '.join([food['name'], *food.get('ingredients', [])])


def search_usda(query, max_results=3):
    url = "https://api.nal.usda.gov/fdc/v1/foods/search"
    params = {
        "query": query,
        "api_key": settings.USDA_API_KEY,
        "pageSize": max_results,
        "dataType": "Survey (FNDDS),SR Legacy",
    }
    try:
        resp = requests.get(url, params=params, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            foods = data.get("foods", [])
            if foods:
                return foods
    except Exception as e:
        logger.warning("USDA API error: %s", e)
    return None


def parse_usda_food(food_item):
    nutrients = {}
    for n in food_item.get("foodNutrients", []):
        name = n.get("nutrientName", "")
        val = n.get("value", 0)
        if "Energy" in name and n.get("unitName") == "KCAL":
            nutrients["calories"] = val
        elif name == "Protein":
            nutrients["protein"] = val
        elif "Carbohydrate" in name:
            nutrients["carbs"] = val
        elif "Total lipid" in name:
            nutrients["fat"] = val
        elif "Fiber" in name:
            nutrients["fiber"] = val

    return {
        "food_name": food_item.get("description", ""),
        "calories": nutrients.get("calories", 0),
        "protein": round(nutrients.get("protein", 0), 1),
        "carbs": round(nutrients.get("carbs", 0), 1),
        "fat": round(nutrients.get("fat", 0), 1),
        "fiber": round(nutrients.get("fiber", 0), 1),
        "serving": "100g",
    }
