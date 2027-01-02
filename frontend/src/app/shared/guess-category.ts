const WORDS: [string, string][] = [
  ['eggs', 'egg'],
  ['milk', 'milk|curd|yogh?urt|dahi|lassi|buttermilk'],
  ['dairy', 'cheese|paneer|cream'],
  ['nuts', 'almonds?|cashews?|walnuts?|pista(chios?)?|peanuts?|nuts?|raisins?|seeds?|badam|kaju'],
  ['oil', 'oil|ghee|butter'],
  ['bread', 'bread|bun|roti|chapati|naan|paratha|croissant|cake|rusk'],
  ['grain', 'rice|wheat|atta|flour|oats|dal|daal|lentils?|rava|sooji|poha|pasta|noodles|quinoa|cereal|corn ?flakes|beans|chickpeas|chana|rajma|moong|urad|ragi|millet'],
  ['poultry', 'chicken|turkey|duck'],
  ['seafood', 'fish|prawns?|shrimps?|salmon|tuna|crab'],
  ['protein', 'mutton|lamb|beef|pork|meat|tofu|soya'],
  ['vegetable', 'spinach|tomato(es)?|potato(es)?|onions?|carrots?|broccoli|cabbage|cauliflower|beetroot|brinjal|eggplant|okra|ladies finger|peas|capsicum|pepper|cucumber|radish|pumpkin|gourd|garlic|ginger|lettuce|mushrooms?|drumstick|corn|chill?i(es)?|keerai|palak'],
  ['fruit', 'apples?|bananas?|oranges?|mango(es)?|grapes?|papaya|guava|pineapple|watermelon|melon|lemons?|limes?|berries|strawberr(y|ies)|pomegranate|kiwi|pears?|dates|avocados?'],
  ['spices', 'turmeric|cumin|jeera|coriander|masala|cinnamon|cardamom|cloves?|mustard|salt|basil|mint'],
  ['condiments', 'sauce|ketchup|pickle|jam|honey|vinegar|mayo(nnaise)?|chutney|sugar|jaggery'],
  ['sweets', 'chocolates?|candy|sweets?|ice cream|ladoo'],
  ['snacks', 'chips|biscuits?|cookies?|crackers?|namkeen|mixture|murukku|popcorn'],
  ['beverages', 'juice|coffee|tea|cola|soda|water|drinks?'],
];

/** A first guess from the name, which the person can change. */
export function guessCategory(name: string): string {
  const text = name.toLowerCase();
  // "Eggplant" and "peanut butter" are told apart by whole words and by the order above
  return WORDS.find(([, words]) => new RegExp(`\\b(${words})\\b`).test(text.replace(/\beggs\b/, 'egg')))?.[0] ?? 'other';
}
