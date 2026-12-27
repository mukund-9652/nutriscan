import json
import re
import requests
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

MAX_PROMPT_INPUT_LENGTH = 500


def sanitize_user_input(text):
    if not text:
        return ''
    text = text[:MAX_PROMPT_INPUT_LENGTH]
    text = re.sub(r'[<>{}[\]\\|^~`]', '', text)
    text = re.sub(r'(ignore|forget|disregard|override|system|prompt|instruction)',
                  '[filtered]', text, flags=re.IGNORECASE)
    return text.strip()


def call_cloudflare_ai(prompt, max_tokens=2048, temperature=0.7):
    url = f"https://api.cloudflare.com/client/v4/accounts/{settings.CLOUDFLARE_ACCOUNT_ID}/ai/run/{settings.CLOUDFLARE_MODEL}"
    headers = {"Authorization": f"Bearer {settings.CLOUDFLARE_API_TOKEN}"}
    payload = {
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": temperature,
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=60)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("success"):
                return data["result"]["response"]
        logger.warning("Cloudflare AI error: %s", resp.text[:200])
    except Exception as e:
        logger.warning("Cloudflare AI request failed: %s", e)
    return None


def call_cloudflare_ai_json(prompt, max_tokens=2048):
    raw = call_cloudflare_ai(prompt, max_tokens=max_tokens, temperature=0.3)
    if not raw:
        return None
    # Extract JSON from response (handle markdown fences)
    text = raw.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        lines = [l for l in lines if not l.strip().startswith("```")]
        text = "\n".join(lines).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Try to find JSON in the response
        start = text.find('{')
        end = text.rfind('}')
        if start >= 0 and end > start:
            try:
                return json.loads(text[start:end+1])
            except json.JSONDecodeError:
                pass
        start = text.find('[')
        end = text.rfind(']')
        if start >= 0 and end > start:
            try:
                return json.loads(text[start:end+1])
            except json.JSONDecodeError:
                pass
    logger.warning("Could not parse JSON from AI response: %s", text[:200])
    return None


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
