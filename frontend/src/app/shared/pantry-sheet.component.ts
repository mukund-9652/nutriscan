import { Component, Input, OnInit, signal } from '@angular/core';
import { inDays } from '../dates';
import { Category, PantryItem } from '../models';
import { ApiService } from '../services/api.service';
import { UiService } from '../services/ui.service';
import { guessCategory } from './guess-category';

@Component({
  selector: 'app-pantry-sheet',
  templateUrl: './pantry-sheet.component.html',
  styleUrls: ['./pantry-sheet.component.scss'],
  standalone: false,
})
export class PantrySheetComponent implements OnInit {
  /** The item to change, or the first values of a new one */
  @Input() item: Partial<PantryItem> = {};

  readonly categories = signal<Category[]>([]);
  readonly saving = signal(false);
  readonly units = ['pcs', 'g', 'kg', 'ml', 'litre', 'pack'];
  readonly dates = [
    { label: '3 days', value: inDays(3) }, { label: '1 week', value: inDays(7) },
    { label: '2 weeks', value: inDays(14) }, { label: '1 month', value: inDays(30) },
  ];
  name = '';
  quantity = 1;
  unit = 'pcs';
  category = '';
  expiry = '';
  private categoryPicked = false;

  constructor(private api: ApiService, private ui: UiService) {}

  ngOnInit() {
    const { item } = this;
    this.name = item.name || item.custom_name || '';
    this.quantity = item.quantity ?? 1;
    this.unit = item.unit || 'pcs';
    this.category = item.category || guessCategory(this.name);
    this.categoryPicked = !!item.category;
    this.expiry = item.expiry_date || '';
    if (!this.units.includes(this.unit)) this.units.unshift(this.unit);
    this.api.getCategories().subscribe({ next: c => this.categories.set(c), error: e => this.ui.fail(e) });
  }

  nameChanged() { if (!this.categoryPicked) this.category = guessCategory(this.name); }
  pickCategory(value: string) { this.category = value; this.categoryPicked = true; }

  changeQuantity(by: number) { this.quantity = Math.max(1, Math.round((+this.quantity || 0) + by)); }

  save() {
    const data: Partial<PantryItem> = {
      quantity: +this.quantity || 1, unit: this.unit, category: this.category || 'other', expiry_date: this.expiry || null,
    };
    if (this.item.product) data.product = this.item.product; else data.custom_name = this.name.trim();
    this.saving.set(true);
    const call = this.item.id ? this.api.updatePantryItem(this.item.id, data) : this.api.addPantryItem(data);
    call.subscribe({
      next: async () => { await this.ui.closeSheet(true); this.ui.say(this.item.id ? 'Saved' : 'Added to your pantry'); },
      error: e => { this.saving.set(false); this.ui.fail(e); },
    });
  }

  delete() {
    this.api.deletePantryItem(this.item.id!).subscribe({
      next: () => this.ui.closeSheet({ deleted: this.item }),
      error: e => this.ui.fail(e),
    });
  }

  close() { this.ui.closeSheet(); }
}
