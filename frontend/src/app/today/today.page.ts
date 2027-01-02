import { Component, OnDestroy, computed, signal } from '@angular/core';
import { Router } from '@angular/router';
import { Subscription } from 'rxjs';
import { daysUntil, expiryText, isoDay, mealForNow } from '../dates';
import { Day, Food, MEALS, Meal, MealType, PantryItem, Recovery, Targets, Today } from '../models';
import { ApiService } from '../services/api.service';
import { UiService } from '../services/ui.service';
import { FoodSheetComponent } from '../shared/food-sheet.component';

const RING = 2 * Math.PI * 52;

@Component({ selector: 'app-today', templateUrl: './today.page.html', styleUrls: ['./today.page.scss'], standalone: false })
export class TodayPage implements OnDestroy {
  readonly ring = RING;
  readonly expiryText = expiryText;
  readonly today = signal<Today | null>(null);
  readonly targets = signal<Targets | null>(null);
  readonly week = signal<Day[]>([]);
  readonly hasPantry = signal(false);
  readonly useSoon = signal<PantryItem[]>([]);
  readonly recovery = signal<Recovery | null>(null);
  readonly name = signal('');
  readonly error = signal('');
  readonly showTips = signal(false);

  readonly ideas = signal<Food[]>([]);
  readonly ideasFor = signal<MealType | null>(null);
  readonly thinking = signal(false);
  readonly ideasError = signal('');

  readonly eaten = computed(() => Math.round(this.today()?.totals.calories ?? 0));
  readonly left = computed(() => (this.targets()?.calories ?? 0) - this.eaten());
  readonly ringOffset = computed(() => RING * (1 - Math.min(1, this.eaten() / (this.targets()?.calories || 1))));
  readonly nutrients = computed(() => (['protein', 'carbs', 'fat'] as const).map(key => {
    const now = Math.round(this.today()?.totals[key] ?? 0), target = this.targets()?.[key] ?? 0;
    return { key, label: key[0].toUpperCase() + key.slice(1), now, target, percent: target ? Math.min(100, now / target * 100) : 0 };
  }));
  readonly meals = computed(() => MEALS.map(meal => {
    const entries = (this.today()?.meals ?? []).filter(m => m.meal_type === meal.value);
    return { ...meal, entries, calories: Math.round(entries.reduce((sum, e) => sum + e.calories, 0)) };
  }));
  /** The meal to plan next: the one for this time, or the one after it if that is already eaten */
  readonly nextMeal = computed<MealType>(() => {
    const eaten = new Set(this.today()?.meals.map(m => m.meal_type));
    const order: MealType[] = ['breakfast', 'lunch', 'dinner'];
    const now = mealForNow();
    return order.slice(Math.max(0, order.indexOf(now))).find(m => !eaten.has(m) && now !== 'snack') ?? 'snack';
  });
  readonly chart = computed(() => {
    const target = this.targets()?.calories ?? 0;
    const top = Math.max(target * 1.15, ...this.week().map(d => d.calories), 1);
    const logged = this.week().filter(d => d.calories > 0);
    return {
      line: 100 - target / top * 100,
      average: logged.length ? Math.round(logged.reduce((sum, d) => sum + d.calories, 0) / logged.length) : 0,
      bars: this.week().map(d => ({
        ...d,
        label: new Date(d.date + 'T12:00').toLocaleDateString('en', { weekday: 'short' }),
        height: d.calories / top * 100,
        isToday: d.date === isoDay(),
        over: d.calories > target * 1.1,
      })),
    };
  });

  private changes: Subscription;

  constructor(private api: ApiService, private ui: UiService, private router: Router) {
    this.changes = ui.foodChanged.subscribe(() => this.load());
  }

  ngOnDestroy() { this.changes.unsubscribe(); }
  ionViewWillEnter() { this.load(); }

  get date() { return new Date().toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' }); }
  get greeting() {
    const hour = new Date().getHours();
    return hour < 4 || hour >= 17 ? 'Good evening' : hour < 12 ? 'Good morning' : 'Good afternoon';
  }

  load() {
    this.error.set('');
    this.api.getToday().subscribe({ next: d => this.today.set(d), error: e => this.error.set(this.ui.errorText(e)) });
    this.api.getTargets().subscribe({ next: t => this.targets.set(t), error: () => {} });
    this.api.getWeek().subscribe({ next: w => this.week.set(w), error: () => {} });
    this.api.getRecovery().subscribe({ next: r => this.recovery.set(r), error: () => {} });
    this.api.me().subscribe({ next: me => this.name.set(me.username[0].toUpperCase() + me.username.slice(1)), error: () => {} });
    this.api.getPantry().subscribe({
      next: items => {
        this.hasPantry.set(!!items.length);
        this.useSoon.set(items
        .filter(i => i.expiry_date && daysUntil(i.expiry_date) >= 0 && daysUntil(i.expiry_date) <= 3)
        .sort((a, b) => a.expiry_date!.localeCompare(b.expiry_date!)));
      },
      error: () => {},
    });
  }

  label(meal: MealType) { return MEALS.find(m => m.value === meal)!.label.toLowerCase(); }

  findIdeas() {
    const meal = this.nextMeal();
    this.thinking.set(true);
    this.ideasError.set('');
    this.api.suggestMeals(meal).subscribe({
      next: answer => { this.ideas.set(answer.ideas); this.ideasFor.set(meal); this.thinking.set(false); },
      error: e => { this.ideasError.set(this.ui.errorText(e)); this.thinking.set(false); },
    });
  }

  async eatIdea(food: Food) {
    const { data } = await this.ui.openSheet(FoodSheetComponent, { foods: [food], mealType: this.ideasFor() });
    if (data) this.ideas.set([]);
  }

  add(mealType: MealType) { this.ui.openSheet(FoodSheetComponent, { mealType }); }
  change(meal: Meal) { this.ui.openSheet(FoodSheetComponent, { meal }); }
  open(page: string) { this.router.navigate(['/tabs', page]); }
}
