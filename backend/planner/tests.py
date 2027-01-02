from datetime import date, timedelta
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase, override_settings

from accounts.models import Allergy, UserProfile
from dashboard.models import ActivityLog
from nutriscan.ai_service import AiUnavailable, ask_ai_json, parse_json
from pantry.models import PantryItem
from .models import MealPlan


def meal(name, *ingredients):
    return {'name': name, 'calories': 400, 'protein': 12, 'carbs': 50, 'fat': 9, 'ingredients': list(ingredients)}


class PlannerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('sam', password='testpass123')
        UserProfile.objects.create(user=self.user)
        Allergy.objects.create(user=self.user, allergen='milk')
        self.client.login(username='sam', password='testpass123')

    def post(self, path, data=None):
        return self.client.post(f'/api/planner/{path}', data or {}, content_type='application/json')

    def week(self, **changed):
        day = {'breakfast': meal('Idli', 'rice'), 'lunch': meal('Dal', 'lentils'),
               'dinner': meal('Khichdi', 'rice', 'moong'), 'snacks': meal('Apple', 'apple'), **changed}
        return {'days': [{'day': i, **day} for i in range(7)]}

    @patch('planner.services.ask_ai_json')
    def test_plan_starts_today_and_has_real_dates(self, ai):
        ai.return_value = self.week()
        days = self.post('generate/').json()['days']
        self.assertEqual(len(days), 7)
        self.assertEqual(days[0]['date'], str(date.today()))
        self.assertEqual(days[6]['date'], str(date.today() + timedelta(days=6)))

    @patch('planner.services.ask_ai_json')
    def test_unsafe_meal_is_replaced(self, ai):
        ai.side_effect = [self.week(lunch=meal('Rice bowl', 'rice', 'curd')),
                          {'meals': [meal(f'Lemon rice {i}', 'rice') for i in range(7)]}]
        days = self.post('generate/').json()['days']
        self.assertTrue(all(d['lunch'][0]['name'].startswith('Lemon rice') for d in days))

    @patch('planner.services.ask_ai_json')
    def test_unsafe_meal_is_left_out_if_the_replacement_is_unsafe_too(self, ai):
        ai.side_effect = [self.week(lunch=meal('Curd rice')), {'meals': [meal('Paneer wrap')] * 7}]
        response = self.post('generate/')
        self.assertTrue(all(d['lunch'] == [] for d in response.json()['days']))
        plan = MealPlan.objects.get()
        self.assertFalse(plan.grocery_items.filter(name__icontains='curd').exists())

    @patch('planner.services.ask_ai_json')
    def test_suggestions_and_swaps_are_checked(self, ai):
        ai.return_value = {'ideas': [meal('Lassi'), meal('Sundal', 'chickpeas')]}
        ideas = self.post('suggest/', {'meal_type': 'snack'}).json()['ideas']
        self.assertEqual([i['name'] for i in ideas], ['Sundal'])

        ai.return_value = self.week()
        plan = self.post('generate/').json()
        ai.return_value = {'meals': [meal('Cheese toast'), meal('Idli'), meal('Poha', 'flattened rice')]}
        swapped = self.post(f"plans/{plan['id']}/swap/", {'day': 0, 'slot': 'breakfast'}).json()
        self.assertEqual(swapped['days'][0]['breakfast'][0]['name'], 'Poha')

    def test_shopping_list_joins_the_same_things(self):
        from .services import shopping_list
        days = [{'lunch': meal('A', 'Onion', 'Almonds (sliced)', 'Water')}, {'lunch': meal('B', 'onions', 'almonds', 'Rice')}]
        self.assertEqual(shopping_list(days, ['Brown rice']), [('Almonds', 2), ('Onion', 2)])

    def test_swap_needs_the_persons_own_plan(self):
        other = MealPlan.objects.create(user=User.objects.create_user('kim'), week_start=date.today())
        self.assertEqual(self.post(f'plans/{other.pk}/swap/', {'day': 0, 'slot': 'lunch'}).status_code, 404)

    @patch('planner.services.ask_ai_json')
    def test_expired_food_is_not_suggested(self, ai):
        PantryItem.objects.create(user=self.user, custom_name='Old beans', expiry_date=date.today() - timedelta(days=2))
        PantryItem.objects.create(user=self.user, custom_name='Spinach', expiry_date=date.today())
        ai.return_value = {'ideas': [meal('Dal')]}
        self.post('suggest/', {'meal_type': 'lunch'})
        prompt = ai.call_args[0][0]
        self.assertIn('Spinach', prompt)
        self.assertNotIn('Old beans', prompt)

    @patch('planner.services.ask_ai_json', side_effect=AiUnavailable('Try again.'))
    def test_ai_failure_is_explained(self, ai):
        response = self.post('generate/')
        self.assertEqual((response.status_code, response.json()['error']), (503, 'Try again.'))
        self.assertFalse(MealPlan.objects.exists())

    @override_settings(AI_DAILY_LIMIT=2)
    def test_daily_limit(self):
        for _ in range(2):
            ActivityLog.objects.create(user=self.user, action='ai_plan')
        self.assertEqual(self.post('generate/').status_code, 429)


@override_settings(AI_PROVIDER='cloudflare', CLOUDFLARE_API_TOKEN='test', CLOUDFLARE_ACCOUNT_ID='test')
class AiClientTests(TestCase):
    def answer(self, result):
        with patch('nutriscan.ai_service.requests.post') as post:
            post.return_value.status_code = 200
            post.return_value.json.return_value = {'result': result}
            return ask_ai_json('hello')

    def test_both_answer_formats(self):
        self.assertEqual(self.answer({'choices': [{'message': {'content': '```json\n{"a": 1}\n```'}}]}), {'a': 1})
        self.assertEqual(self.answer({'response': '{"a": 1}'}), {'a': 1})

    def test_no_json(self):
        with self.assertRaises(AiUnavailable):
            self.answer({'response': 'Sorry, no.'})
        self.assertEqual(parse_json('Here you go: [1, 2] Enjoy!'), [1, 2])
