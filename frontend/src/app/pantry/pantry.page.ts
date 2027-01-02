import { Component, computed, signal } from '@angular/core';
import { daysUntil, expiryText } from '../dates';
import { Category, PantryItem } from '../models';
import { ApiService } from '../services/api.service';
import { RemindersService } from '../services/reminders.service';
import { UiService } from '../services/ui.service';
import { PantrySheetComponent } from '../shared/pantry-sheet.component';

@Component({ selector: 'app-pantry', templateUrl: './pantry.page.html', styleUrls: ['./pantry.page.scss'], standalone: false })
export class PantryPage {
  readonly expiryText = expiryText;
  readonly daysUntil = daysUntil;
  readonly items = signal<PantryItem[] | null>(null);
  readonly categories = signal<Category[]>([]);
  readonly error = signal('');

  readonly soon = computed(() => (this.items() ?? [])
    .filter(i => i.expiry_date && daysUntil(i.expiry_date) <= 3)
    .sort((a, b) => a.expiry_date!.localeCompare(b.expiry_date!)));
  readonly groups = computed(() => {
    const soon = new Set(this.soon());
    return this.categories()
      .map(c => ({ ...c, items: (this.items() ?? []).filter(i => i.category === c.value && !soon.has(i)) }))
      .filter(g => g.items.length);
  });

  constructor(private api: ApiService, private ui: UiService, private reminders: RemindersService) {}

  ionViewWillEnter() { this.load(); }

  load() {
    this.error.set('');
    this.api.getCategories().subscribe({ next: c => this.categories.set(c), error: () => {} });
    this.api.getPantry().subscribe({
      next: items => { this.items.set(items); this.reminders.plan(items); },
      error: e => this.error.set(this.ui.errorText(e)),
    });
  }

  emoji(item: PantryItem) { return this.categories().find(c => c.value === item.category)?.emoji ?? '📦'; }

  async edit(item: Partial<PantryItem> = {}) {
    const { data } = await this.ui.openSheet(PantrySheetComponent, { item });
    if (data) this.load();
    if (data?.deleted) {
      const { id, ...copy } = data.deleted;
      this.ui.say(`Deleted ${copy.name}`, () => this.api.addPantryItem(copy).subscribe({ next: () => this.load(), error: e => this.ui.fail(e) }));
    }
  }
}
