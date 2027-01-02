import { Component, computed, signal } from '@angular/core';
import { daysUntil, isoDay } from '../dates';
import { Food, Grocery, MEALS, MealType, Plan, PlanDay, Slot } from '../models';
import { ApiService } from '../services/api.service';
import { UiService } from '../services/ui.service';
import { FoodSheetComponent } from '../shared/food-sheet.component';

@Component({ selector: 'app-planner', templateUrl: './planner.page.html', styleUrls: ['./planner.page.scss'], standalone: false })
export class PlannerPage {
  readonly slots = MEALS;
  readonly plan = signal<Plan | null>(null);
  readonly loaded = signal(false);
  readonly grocery = signal<Grocery[]>([]);
  readonly day = signal(0);
  readonly view = signal<'meals' | 'shopping'>('meals');
  readonly making = signal(false);
  readonly swapping = signal<string>('');
  readonly error = signal('');

  readonly days = computed(() => (this.plan()?.days ?? []).map(d => ({
    ...d,
    short: d.date === isoDay() ? 'Today' : d.day_name.slice(0, 3),
    number: +d.date.slice(8),
    calories: MEALS.reduce((sum, m) => sum + (d[m.slot][0]?.calories ?? 0), 0),
  })));
  readonly shown = computed(() => this.days().find(d => d.day === this.day()) ?? this.days()[0]);
  readonly over = computed(() => !!this.days().length && daysUntil(this.days().at(-1)!.date) < 0);
  readonly bought = computed(() => this.grocery().filter(g => g.is_purchased).length);

  constructor(private api: ApiService, private ui: UiService) {}

  ionViewWillEnter() { if (!this.making()) this.load(); }

  load() {
    this.error.set('');
    this.api.getPlans().subscribe({
      next: plans => {
        if (!plans.length) { this.loaded.set(true); return; }
        this.api.getPlan(plans[0].id).subscribe({ next: plan => this.show(plan), error: e => this.fail(e) });
      },
      error: e => this.fail(e),
    });
  }

  private show(plan: Plan) {
    const isNew = plan.id !== this.plan()?.id;
    this.plan.set(plan);
    this.loaded.set(true);
    if (isNew) this.day.set(plan.days.find(d => d.date === isoDay())?.day ?? 0);
    this.api.getGroceryList(plan.id).subscribe({ next: list => this.grocery.set(list), error: () => {} });
  }

  private fail(e: unknown) { this.error.set(this.ui.errorText(e)); this.loaded.set(true); }

  async make() {
    if (this.plan() && !this.over()
      && !await this.ui.confirm('Make a new plan?', 'It replaces this week and its shopping list.', 'Make a new plan')) return;
    this.making.set(true);
    this.error.set('');
    this.api.generatePlan().subscribe({
      next: plan => { this.making.set(false); this.view.set('meals'); this.show(plan); },
      error: e => { this.making.set(false); this.error.set(this.ui.errorText(e)); },
    });
  }

  swap(day: PlanDay, slot: Slot) {
    this.swapping.set(day.day + slot);
    this.api.swapMeal(this.plan()!.id, day.day, slot).subscribe({
      next: plan => { this.swapping.set(''); this.show(plan); },
      error: e => { this.swapping.set(''); this.ui.fail(e); },
    });
  }

  eat(food: Food, mealType: MealType) { this.ui.openSheet(FoodSheetComponent, { foods: [food], mealType }); }

  tick(item: Grocery) {
    this.api.toggleGrocery(item.id).subscribe({
      next: saved => this.grocery.update(list => list.map(g => g.id === saved.id ? saved : g)),
      error: e => this.ui.fail(e),
    });
  }
}
