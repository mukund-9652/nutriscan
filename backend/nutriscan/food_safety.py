"""Fixed word rules for allergies and diets. The AI never decides what is safe.

A wrong "no" only costs a suggestion, a wrong "yes" can hurt someone, so the lists lean towards "no".
"""
import re

MEAT = ('chicken mutton lamb beef pork bacon ham sausage turkey duck goat keema pepperoni salami steak meat '
        'meatball veal venison chorizo prosciutto gelatin gelatine lard tallow liver kebab').split()
PORK = 'pork bacon ham pepperoni salami chorizo prosciutto lard gelatin gelatine'.split()
ALCOHOL = 'wine beer rum vodka whisky whiskey brandy gin liqueur champagne sherry alcohol'.split()
SWEET = ('sugar jaggery honey syrup jam candy soda cola juice sweets jalebi halwa ladoo laddu kheer payasam cake cookie '
         'donut doughnut').split() + ['ice cream', 'gulab jamun', 'condensed milk']

ALLERGEN_WORDS = {
    'milk': 'milk curd yogurt yoghurt dahi paneer cheese butter ghee cream raita lassi buttermilk chaas khoya mawa '
            'malai whey casein kheer payasam rasmalai mozzarella parmesan feta cheddar ricotta custard rabri latte '
            'cappuccino kefir makhani korma lactose dairy moru'.split() + ['gulab jamun', 'pal payasam', 'milk chocolate'],
    'wheat': 'wheat gluten atta maida roti chapati chapathi naan paratha parotta puri poori bread toast pasta noodle '
             'spaghetti macaroni semolina sooji suji rava upma couscous bulgur barley rye seitan biscuit cookie cake '
             'pizza burger sandwich samosa flour wrap tortilla cracker bagel croissant pancake waffle vermicelli '
             'semiya malt beer phulka kulcha bhatura bun muffin pastry breadcrumb ramen maggi'.split() + ['soy sauce'],
    'tree_nuts': 'almond cashew walnut pistachio pecan hazelnut macadamia nut praline marzipan badam kaju nutella '
                 'pesto korma granola'.split(),
    'peanuts': 'peanut groundnut satay chikki nut'.split(),
    'eggs': 'egg omelette omelet mayonnaise mayo meringue frittata aioli pancake waffle custard cake quiche '
            'shakshuka albumen'.split() + ['french toast'],
    'soy': 'soy soya tofu edamame tempeh miso tamari soybean'.split(),
    'fish': 'fish salmon tuna cod anchovy anchovies sardine mackerel trout tilapia rohu hilsa pomfret basa haddock '
            'surimi worcestershire'.split(),
    'shellfish': 'shellfish shrimp prawn crab lobster clam mussel oyster scallop squid calamari octopus crayfish '
                 'crustacean mollusc'.split(),
    'sesame': 'sesame tahini til hummus gingelly halva'.split() + ["za'atar"],
}

SEAFOOD = ALLERGEN_WORDS['fish'] + ALLERGEN_WORDS['shellfish']
DIET_WORDS = {
    'vegetarian': MEAT + SEAFOOD,
    'vegan': MEAT + SEAFOOD + ALLERGEN_WORDS['milk'] + ALLERGEN_WORDS['eggs'] + ['honey'],
    'halal': PORK + ALCOHOL,
    'kosher': PORK + ALLERGEN_WORDS['shellfish'],
    'lactose_free': ALLERGEN_WORDS['milk'],
    'gluten_free': ALLERGEN_WORDS['wheat'],
    'keto': SWEET + 'rice roti chapati naan paratha bread pasta noodle potato idli dosa oats oatmeal poha upma '
                    'quinoa banana mango'.split(),
    'diabetic': SWEET,
}

# Names that hold a word from a list without holding the food itself
NOT_THAT_FOOD = {
    'milk': r"(coconut|almond|soy|soya|oat|rice|cashew|hemp) (milk|cream|yogh?urt|curd)|"
            r"(peanut|almond|cashew|nut|cocoa|shea|apple) butter|butter ?bean|cream of tartar|"
            r"(dairy|lactose)[- ]free",
    'wheat': r"(rice|corn|almond|coconut|gram|chickpea|besan|ragi|jowar|bajra|millet|tapioca|potato) "
             r"(flour|noodle|roti|tortilla|vermicelli|upma|cracker|cake|bread|dosa)s?|buckwheat|gluten[- ]free",
    'meat': r"goat('s)? cheese|(jackfruit|soya?|veg(an|etarian|gie)?) (meat|keema|kebab|sausage|steak)s?",
    'eggs': r"egg[- ]?(less|free)( \w+)?",
    'tree_nuts': r"(nut|almond)[- ]free|(coco|pea|ground|dough|dou)nuts?|betel nut",
    'peanuts': r"(nut|peanut)[- ]free|(coco|dough|dou)nuts?|betel nut",
}
USES = {
    'vegetarian': ['meat'], 'vegan': ['meat', 'milk', 'eggs'], 'lactose_free': ['milk'], 'gluten_free': ['wheat'],
    'keto': ['milk'], 'halal': [], 'kosher': [], 'diabetic': [],
}


def _found(words, text, exceptions):
    for name in exceptions:
        if name in NOT_THAT_FOOD:
            text = re.sub(r'\b(' + NOT_THAT_FOOD[name] + r')\b', ' ', text)
    pattern = r'\b(' + '|'.join(re.escape(w) for w in words) + r')(s|es)?\b'
    match = re.search(pattern, text)
    return match.group(1) if match else None


def allergens_in(text, allergies):
    """The person's own allergens named in the text, with the word that gave each away."""
    text = str(text).lower()
    hits = {}
    for allergy in allergies:
        word = _found(ALLERGEN_WORDS.get(allergy, [allergy.replace('_', ' ')]), text, [allergy])
        if word:
            hits[allergy] = word
    return hits


def diets_broken_by(text, restrictions):
    text = str(text).lower()
    hits = {}
    for diet in restrictions:
        word = _found(DIET_WORDS.get(diet, []), text, USES.get(diet, [])) if diet in DIET_WORDS else None
        if word:
            hits[diet] = word
    return hits


def is_safe(text, allergies, restrictions):
    return not allergens_in(text, allergies) and not diets_broken_by(text, restrictions)


def label(value):
    return value.replace('_', ' ')


def warnings_for(text, allergies, restrictions):
    warnings = [f'Contains {label(a)} ({w})' if label(a) != w else f'Contains {w}'
                for a, w in allergens_in(text, allergies).items()]
    return warnings + [f'Not {label(d)}: {w}' for d, w in diets_broken_by(text, restrictions).items()]
