import { Component, Input, OnInit, signal } from '@angular/core';
import { Router } from '@angular/router';
import { Observable } from 'rxjs';
import { isoDay, mealForNow } from '../dates';
import { Food, MEALS, Meal, MealType, Nutrients } from '../models';
import { ApiService } from '../services/api.service';
import { UiService } from '../services/ui.service';
import { pickPhoto, shrinkPhoto } from './photo';

interface Line { food: Food; portion: number; open: boolean; }

/** Everything for adding food: say it, photograph it, scan it or repeat it, then check the values and save. */
@Component({
  selector: 'app-food-sheet',
  templateUrl: './food-sheet.component.html',
  styleUrls: ['./food-sheet.component.scss'],
  standalone: false,
})
export class FoodSheetComponent implements OnInit {
  /** Foods that are already known, such as a planned meal: goes straight to the check */
  @Input() foods: Food[] = [];
  @Input() mealType: MealType = mealForNow();
  /** An entry from today, to change or delete it */
  @Input() meal?: Meal;

  readonly meals = MEALS;
  readonly fields: { key: keyof Nutrients; label: string }[] = [
    { key: 'calories', label: 'Calories' }, { key: 'protein', label: 'Protein (g)' },
    { key: 'carbs', label: 'Carbs (g)' }, { key: 'fat', label: 'Fat (g)' },
  ];
  readonly drinks = [
    { value: 'beer', label: '🍺 Beer' }, { value: 'wine', label: '🍷 Wine' }, { value: 'spirits', label: '🥃 Spirits' },
    { value: 'cocktail', label: '🍹 Cocktail' }, { value: 'other', label: '🍶 Other' },
  ];

  readonly step = signal<'add' | 'working' | 'check' | 'drink'>('add');
  readonly lines = signal<Line[]>([]);
  readonly recent = signal<Meal[]>([]);
  readonly error = signal('');
  readonly estimated = signal(false);
  readonly saving = signal(false);
  readonly photo = signal('');
  readonly drinksAlcohol = signal(false);
  description = '';
  drink = 'beer';
  drinkCount = 1;

  constructor(private api: ApiService, private ui: UiService, private router: Router) {}

  ngOnInit() {
    if (this.meal) {
      const { food_name, calories, protein, carbs, fat, fiber } = this.meal;
      this.mealType = this.meal.meal_type;
      this.check([{ name: food_name, calories, protein, carbs, fat, fiber }], false);
      this.lines()[0].open = true;
    } else if (this.foods.length) {
      this.check(this.foods, false);
    } else {
      this.api.getRecentFoods().subscribe({ next: meals => this.recent.set(meals), error: () => {} });
      this.api.getProfile().subscribe({ next: p => this.drinksAlcohol.set(p.drinks_alcohol), error: () => {} });
    }
  }

  get mealLabel() { return MEALS.find(m => m.value === this.mealType)!.label.toLowerCase(); }

  estimate() {
    const description = this.description.trim();
    if (description) this.ask({ description });
  }

  async usePhoto(camera: boolean) {
    const file = await pickPhoto(camera);
    if (!file) return;
    try {
      const image = await shrinkPhoto(file);
      this.photo.set(image);
      this.ask({ image, description: this.description.trim() });
    } catch {
      this.error.set("This picture can't be opened. Please try another one.");
    }
  }

  private ask(what: { description?: string; image?: string }) {
    this.error.set('');
    this.step.set('working');
    this.api.estimate(what).subscribe({
      next: answer => this.check(answer.items, answer.source === 'ai_estimate'),
      error: e => { this.error.set(this.ui.errorText(e)); this.photo.set(''); this.step.set('add'); },
    });
  }

  typeIn() {
    this.check([{ name: this.description.trim(), calories: 0, protein: 0, carbs: 0, fat: 0, fiber: 0 }], false);
    this.lines()[0].open = true;
  }

  repeat(meal: Meal) { this.check([{ ...meal, name: meal.food_name }], false); }

  private check(foods: Food[], estimated: boolean) {
    this.lines.set(foods.map(food => ({ food: { ...food }, portion: 1, open: false })));
    this.estimated.set(estimated);
    this.step.set('check');
  }

  value(line: Line, key: keyof Nutrients) {
    const value = (line.food[key] || 0) * line.portion;
    return key === 'calories' ? Math.round(value) : Math.round(value * 10) / 10;
  }

  setValue(line: Line, key: keyof Nutrients, value: string) {
    line.food[key] = Math.max(0, +value || 0) / line.portion;
  }

  changePortion(line: Line, by: number) { line.portion = Math.min(10, Math.max(0.5, line.portion + by)); }

  remove(line: Line) {
    this.lines.update(lines => lines.filter(l => l !== line));
    if (!this.lines().length) this.startOver();
  }

  startOver() { this.photo.set(''); this.step.set('add'); this.ngOnInit(); }

  total() { return this.lines().reduce((sum, line) => sum + this.value(line, 'calories'), 0); }

  ready() { return this.lines().every(line => line.food.name.trim()) && !this.saving(); }

  save() {
    const entries = this.lines().map(line => ({
      date: this.meal?.date ?? isoDay(),
      meal_type: this.mealType,
      food_name: line.food.name.trim().slice(0, 200),
      calories: this.value(line, 'calories'),
      protein: this.value(line, 'protein'),
      carbs: this.value(line, 'carbs'),
      fat: this.value(line, 'fat'),
      fiber: this.value(line, 'fiber'),
    }));
    this.saving.set(true);
    const call: Observable<unknown> = this.meal ? this.api.updateMeal(this.meal.id, entries[0]) : this.api.logMeals(entries);
    call.subscribe({
      next: () => this.done(this.meal ? 'Saved' : `Added to ${this.mealLabel}`),
      error: e => { this.saving.set(false); this.ui.fail(e); },
    });
  }

  deleteMeal() {
    const { id, ...copy } = this.meal!;
    this.api.deleteMeal(id).subscribe({
      next: () => this.done(`Deleted ${copy.food_name}`, () =>
        this.api.logMeals([copy]).subscribe({ next: () => this.ui.foodChanged.next(), error: e => this.ui.fail(e) })),
      error: e => this.ui.fail(e),
    });
  }

  saveDrink() {
    this.saving.set(true);
    this.api.logDrink(this.drink, this.drinkCount).subscribe({
      next: () => this.done('Drink added'),
      error: e => { this.saving.set(false); this.ui.fail(e); },
    });
  }

  async scan() {
    await this.ui.closeSheet();
    this.router.navigate(['/tabs/scan'], { queryParams: { at: Date.now() } });
  }

  close() { this.ui.closeSheet(); }

  private async done(message: string, undo?: () => void) {
    this.ui.foodChanged.next();
    await this.ui.closeSheet(true);
    this.ui.say(message, undo);
  }
}
