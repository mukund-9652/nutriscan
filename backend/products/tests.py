from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase

from accounts.models import Allergy, DietaryRestriction, UserProfile
from nutriscan.food_safety import allergens_in, diets_broken_by
from .models import Product
from .services import get_personal_verdict


class FoodWordTests(SimpleTestCase):
    def test_allergens_by_their_everyday_names(self):
        for text, allergy in [
            ('Palak paneer', 'milk'), ('Rice with curd', 'milk'), ('Ghee roast dosa', 'milk'),
            ('lactose-free milk', 'milk'), ('Chapatis and dal', 'wheat'), ('Rava upma', 'wheat'),
            ('Stir fry , soy sauce', 'wheat'), ('Badam kheer', 'tree_nuts'), ('mixed nuts', 'peanuts'),
            ('Groundnut chutney', 'peanuts'), ('Masala omelette', 'eggs'), ('Prawn curry', 'shellfish'),
            ('Hummus', 'sesame'), ('Tofu', 'soy'), ('2 eggs', 'eggs'),
        ]:
            self.assertIn(allergy, allergens_in(text, [allergy]), text)

    def test_names_that_only_sound_like_an_allergen(self):
        for text, allergy in [
            ('Coconut milk curry', 'milk'), ('Peanut butter', 'milk'), ('Eggplant curry', 'eggs'),
            ('Coconut chutney', 'tree_nuts'), ('Doughnut', 'peanuts'), ('Ragi roti', 'wheat'),
            ('Buckwheat porridge', 'wheat'), ('Butternut squash', 'milk'), ('Lentil soup', 'sesame'),
        ]:
            self.assertEqual(allergens_in(text, [allergy]), {}, text)

    def test_diets(self):
        for text, diet in [
            ('Chicken biryani', 'vegetarian'), ('Fish curry', 'vegetarian'), ('Marshmallow , gelatin', 'vegetarian'),
            ('Paneer tikka', 'vegan'), ('Honey toast', 'vegan'), ('Ham sandwich', 'halal'), ('Prawns', 'kosher'),
            ('Bread', 'gluten_free'), ('Lassi', 'lactose_free'),
        ]:
            self.assertIn(diet, diets_broken_by(text, [diet]), text)
        for text, diet in [('Paneer tikka', 'vegetarian'), ('Dal and rice', 'vegan'), ('Jackfruit meat', 'vegan'),
                           ('Chicken curry', 'halal')]:
            self.assertEqual(diets_broken_by(text, [diet]), {}, text)


class VerdictTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('sam', password='testpass123')
        self.profile = UserProfile.objects.create(user=self.user, goal='maintain')
        self.nutella = Product(
            name='Nutella', calories=539, protein=6.3, carbs=57.5, fat=30.9, sugar=56.3, sodium=0.04,
            allergens=['milk', 'nuts', 'soybeans'],
            raw_data={'ingredients_text': 'Sugar, palm oil, hazelnuts, skimmed milk powder, cocoa',
                      'ingredients_analysis_tags': ['en:non-vegan', 'en:vegetarian'],
                      'nutriments': {'saturated-fat_100g': 10.6}})
        self.lentils = Product(name='Red lentils', calories=350, protein=24, carbs=60, fat=1, fiber=11, sugar=1,
                               raw_data={'ingredients_text': 'Red lentils'})

    def verdict(self, product):
        return get_personal_verdict(product, self.user)

    def test_sugary_food_is_never_simply_fine(self):
        self.assertEqual(self.verdict(self.nutella)['verdict'], 'caution')

    def test_health_and_goal_add_reasons(self):
        self.profile.has_diabetes, self.profile.goal = True, 'lose'
        self.profile.save()
        text = ' '.join(self.verdict(self.nutella)['warnings'])
        self.assertIn('diabetes', text)
        self.assertIn('small portion', text)

    def test_plain_food_is_fine(self):
        self.assertEqual(self.verdict(self.lentils)['verdict'], 'ok')

    def test_allergen(self):
        Allergy.objects.create(user=self.user, allergen='tree_nuts')
        self.assertEqual(self.verdict(self.nutella)['verdict'], 'avoid')

    def test_allergen_only_named_in_the_ingredients(self):
        Allergy.objects.create(user=self.user, allergen='milk')
        self.nutella.allergens = []
        self.assertEqual(self.verdict(self.nutella)['verdict'], 'avoid')

    def test_traces(self):
        Allergy.objects.create(user=self.user, allergen='peanuts')
        self.lentils.raw_data['traces_tags'] = ['en:peanuts']
        self.assertEqual(self.verdict(self.lentils)['verdict'], 'avoid')

    def test_no_allergen_data_is_not_called_safe(self):
        Allergy.objects.create(user=self.user, allergen='peanuts')
        self.lentils.raw_data = {}
        self.assertEqual(self.verdict(self.lentils)['verdict'], 'unknown')

    def test_ham_for_a_vegetarian(self):
        DietaryRestriction.objects.create(user=self.user, restriction='vegetarian')
        ham = Product(name='Smoked ham', calories=110, protein=20, raw_data={'ingredients_text': 'Pork, salt'})
        self.assertEqual(self.verdict(ham)['verdict'], 'avoid')

    def test_halal_is_never_confirmed_without_a_label(self):
        DietaryRestriction.objects.create(user=self.user, restriction='halal')
        self.assertEqual(self.verdict(self.lentils)['verdict'], 'unknown')
