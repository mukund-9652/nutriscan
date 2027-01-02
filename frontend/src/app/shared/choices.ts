export interface Choice { value: string; label: string; }

export const ALLERGENS: Choice[] = [
  { value: 'milk', label: 'Milk' }, { value: 'eggs', label: 'Eggs' }, { value: 'wheat', label: 'Wheat' },
  { value: 'peanuts', label: 'Peanuts' }, { value: 'tree_nuts', label: 'Tree nuts' }, { value: 'soy', label: 'Soy' },
  { value: 'fish', label: 'Fish' }, { value: 'shellfish', label: 'Shellfish' }, { value: 'sesame', label: 'Sesame' },
];
export const DIETS: Choice[] = [
  { value: 'vegetarian', label: 'Vegetarian' }, { value: 'vegan', label: 'Vegan' }, { value: 'halal', label: 'Halal' },
  { value: 'kosher', label: 'Kosher' }, { value: 'gluten_free', label: 'Gluten free' },
  { value: 'lactose_free', label: 'Lactose free' }, { value: 'keto', label: 'Keto' }, { value: 'diabetic', label: 'Low sugar' },
];
export const GOALS: Choice[] = [
  { value: 'lose', label: 'Lose weight' }, { value: 'maintain', label: 'Stay' }, { value: 'gain', label: 'Gain muscle' },
];
export const GENDERS: Choice[] = [
  { value: 'female', label: 'Female' }, { value: 'male', label: 'Male' }, { value: 'other', label: 'Other' },
];
export const ACTIVITY: Choice[] = [
  { value: 'sedentary', label: 'Mostly sitting' }, { value: 'light', label: 'Light' }, { value: 'moderate', label: 'Moderate' },
  { value: 'active', label: 'Active' }, { value: 'extra', label: 'Very active' },
];
