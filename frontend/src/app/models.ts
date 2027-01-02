export type MealType = 'breakfast' | 'lunch' | 'dinner' | 'snack';
export type Slot = 'breakfast' | 'lunch' | 'dinner' | 'snacks';

export interface Nutrients { calories: number; protein: number; carbs: number; fat: number; fiber: number; }

export interface Food extends Nutrients {
  name: string;
  amount?: string;
  ingredients?: string[];
  why?: string;
  warnings?: string[];
}

export interface Meal extends Nutrients { id: number; date: string; meal_type: MealType; food_name: string; }
export interface Today { totals: Nutrients; meals: Meal[]; }
export interface Targets extends Nutrients { is_personal: boolean; }
export interface Day { date: string; calories: number; }

export interface PantryItem {
  id: number;
  product: number | null;
  custom_name: string;
  name: string;
  category: string;
  quantity: number;
  unit: string;
  expiry_date: string | null;
}
export interface Category { value: string; label: string; emoji: string; }

export interface PlanDay { day: number; date: string; day_name: string; breakfast: Food[]; lunch: Food[]; dinner: Food[]; snacks: Food[]; }
export interface Plan { id: number; week_start: string; days: PlanDay[]; }
export interface Grocery { id: number; name: string; quantity: string; is_purchased: boolean; }

export interface Product extends Nutrients {
  id: number;
  name: string;
  brand: string;
  image_url: string;
  sugar: number;
  sodium: number;
  serving_size: string;
  serving_grams: number | null;
  verdict: { verdict: 'avoid' | 'unknown' | 'caution' | 'ok'; warnings: string[]; good_points: string[] };
}

export interface Profile {
  username: string;
  age: number | null;
  gender: string;
  height_cm: number | null;
  weight_kg: number | null;
  activity_level: string;
  goal: string;
  bmi: number | null;
  bmi_category: string | null;
  daily_calorie_target: number | null;
  smokes: boolean;
  smoking_frequency: string;
  drinks_alcohol: boolean;
  drinking_frequency: string;
  has_diabetes: boolean;
  diabetes_type: string;
  has_hypertension: boolean;
  has_cholesterol: boolean;
  meal_preference: string;
}

export interface Recovery {
  active: boolean;
  total_drinks: number;
  hours_since_last: number;
  ai_powered: boolean;
  tips: { icon: string; title: string; detail: string }[];
}

export const MEALS: { value: MealType; slot: Slot; label: string }[] = [
  { value: 'breakfast', slot: 'breakfast', label: 'Breakfast' },
  { value: 'lunch', slot: 'lunch', label: 'Lunch' },
  { value: 'dinner', slot: 'dinner', label: 'Dinner' },
  { value: 'snack', slot: 'snacks', label: 'Snack' },
];
