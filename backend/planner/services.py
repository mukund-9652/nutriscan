import re

from nutriscan.ai_service import ask_ai_json, clean_food, food_text
from nutriscan.food_safety import is_safe

SLOTS = ('breakfast', 'lunch', 'dinner', 'snacks')
SHARE_OF_DAY = {'breakfast': 0.25, 'lunch': 0.35, 'dinner': 0.3, 'snacks': 0.1}
MEAL_SHAPE = ('{"name": "", "calories": 0, "protein": 0, "carbs": 0, "fat": 0, "fiber": 0, '
              '"ingredients": ["main ingredients, at most 6"]}')
MEAL_RULES = """- Ordinary home cooking, with normal portions for one person.
- Name every ingredient that an allergic person would want to know about.
- Calories and grams for the whole portion."""


def _safe(meal, person):
    return meal if meal and is_safe(food_text(meal), person.allergies, person.restrictions) else None


def _pantry_line(pantry):
    return ', '.join(pantry[:40]) or 'nothing listed'


def make_week(person, pantry, day_names):
    """Seven days of meals. A meal that breaks an allergy or diet rule is asked for again once, then left out."""
    targets = ', '.join(f'{slot} about {round(person.calorie_target * share)}' for slot, share in SHARE_OF_DAY.items())
    data = ask_ai_json(f"""Plan 7 days of meals for one person, starting on {day_names[0]}.

About them:
{person.describe()}

Food at home, first to be used up comes first: {_pantry_line(pantry)}

Rules:
{MEAL_RULES}
- Calories per meal: {targets}.
- Use up the food at home in the first days, but don't build the whole week on it.
- Make it varied: a different breakfast every day, and lunch and dinner from different pulses, vegetables and grains.
- Buy about 20 other ingredients for the week, such as more vegetables, pulses and fruit. Use each in two or more meals.

Return only JSON, with day 0 to 6:
{{"days": [{{"day": 0, "breakfast": {MEAL_SHAPE}, "lunch": {{}}, "dinner": {{}}, "snacks": {{}}}}]}}""",
                       max_tokens=6000)

    raw_days = data.get('days') if isinstance(data, dict) else data
    raw_days = [d for d in raw_days or [] if isinstance(d, dict)][:7]
    days = []
    for index in range(7):
        raw = raw_days[index] if index < len(raw_days) else {}
        days.append({slot: _safe(clean_food(_first(raw.get(slot))), person) for slot in SLOTS})

    missing = [(i, slot) for i, day in enumerate(days) for slot in SLOTS if not day[slot]]
    if missing and len(missing) < 28:
        names = [meal['name'] for day in days for meal in day.values() if meal]
        for (i, slot), meal in zip(missing, _replacements(person, pantry, missing, names)):
            days[i][slot] = meal
    return days


def _first(value):
    return value[0] if isinstance(value, list) and value else value


def _replacements(person, pantry, missing, avoid):
    wanted = ', '.join(f'{slot} (about {round(person.calorie_target * SHARE_OF_DAY[slot])} kcal)' for _, slot in missing)
    data = ask_ai_json(f"""Suggest {len(missing)} meals for one person: {wanted}.

About them:
{person.describe()}

Food at home: {_pantry_line(pantry)}
Already planned, don't repeat: {', '.join(avoid) or 'nothing'}

Rules:
{MEAL_RULES}

Return only JSON, in the same order: {{"meals": [{MEAL_SHAPE}]}}""", max_tokens=250 * len(missing) + 300)
    meals = data.get('meals') if isinstance(data, dict) else data
    meals = [_safe(clean_food(m), person) for m in (meals if isinstance(meals, list) else [])]
    return meals + [None] * len(missing)


def swap_meal(person, pantry, slot, avoid):
    """Asks for three, so one that breaks a rule doesn't leave the person with nothing."""
    meals = _replacements(person, pantry, [(0, slot)] * 3, avoid)
    avoided = {name.lower() for name in avoid}
    return next((m for m in meals if m and m['name'].lower() not in avoided), None)


def suggest_meals(person, pantry, slot, calories, eaten):
    data = ask_ai_json(f"""Suggest 4 different ideas for {'a snack' if slot == 'snack' else slot} now, for one person.

About them:
{person.describe()}

Food at home, first to be used up comes first: {_pantry_line(pantry)}
Already eaten today: {', '.join(eaten) or 'nothing'}

Rules:
{MEAL_RULES}
- Each idea has about {calories} kcal or less.
- Use the food at home where it fits.
- "why" is one short plain reason, such as "Uses up the spinach". No health claims.

Return only JSON: {{"ideas": [{MEAL_SHAPE[:-1]}, "why": ""}}]}}""", max_tokens=1200, temperature=0.7)
    ideas = data.get('ideas') if isinstance(data, dict) else data
    ideas = [_safe(clean_food(i), person) for i in (ideas if isinstance(ideas, list) else [])]
    return [i for i in ideas if i][:3]


def shopping_list(days, pantry):
    """Ingredients of the plan that aren't at home, counted by meals."""
    at_home = [p.lower() for p in pantry]
    counts = {}
    for day in days:
        for meal in day.values():
            for item in (meal or {}).get('ingredients', []):
                # "Almonds (sliced)" and "almonds" are one thing to buy
                name = re.sub(r'\(.*?\)', '', item).strip(' .').lower()
                name = next((n for n in counts if n in (name + 's', name.removesuffix('s'))), name)
                if not name or name in ('water', 'salt') or any(name in p or p in name for p in at_home if len(p) > 2):
                    continue
                counts[name] = counts.get(name, 0) + 1
    return [(name.capitalize(), count) for name, count in sorted(counts.items(), key=lambda c: (-c[1], c[0]))]
