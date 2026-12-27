import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { AlertController, ActionSheetController } from '@ionic/angular/lazy';
import { ApiService } from '../services/api.service';

@Component({
  selector: 'app-pantry',
  templateUrl: './pantry.page.html',
  styleUrls: ['./pantry.page.scss'],
  standalone: false,
})
export class PantryPage implements OnInit {
  items: any[] = [];
  expiring: any[] = [];
  categories: any[] = [];
  categoryMap: Record<string, { label: string; emoji: string }> = {};
  groupedItems: { category: string; label: string; emoji: string; items: any[] }[] = [];

  constructor(
    private api: ApiService,
    private alertCtrl: AlertController,
    private actionSheetCtrl: ActionSheetController,
    private cdr: ChangeDetectorRef,
  ) {}

  ngOnInit() { this.load(); }

  ionViewWillEnter() { this.load(); }

  load() {
    this.api.getPantry().subscribe(items => { this.items = items; this.buildGroups(); this.cdr.detectChanges(); });
    this.api.getExpiringItems().subscribe(items => { this.expiring = items; this.cdr.detectChanges(); });
    this.api.getCategories().subscribe(cats => {
      this.categories = cats;
      this.categoryMap = {};
      cats.forEach((c: any) => this.categoryMap[c.value] = { label: c.label, emoji: c.emoji || '📦' });
      this.buildGroups();
      this.cdr.detectChanges();
    });
  }

  buildGroups() {
    const map = new Map<string, any[]>();
    this.items.forEach(item => {
      const cat = item.category || 'other';
      if (!map.has(cat)) map.set(cat, []);
      map.get(cat)!.push(item);
    });
    this.groupedItems = Array.from(map.entries()).map(([cat, items]) => ({
      category: cat,
      label: this.categoryMap[cat]?.label || cat,
      emoji: this.getCategoryEmoji(cat),
      items,
    }));
  }

  async addItem() {
    const alert = await this.alertCtrl.create({
      header: 'Add Pantry Item',
      inputs: [
        { name: 'custom_name', placeholder: 'Item name', type: 'text' },
        { name: 'quantity', placeholder: 'Quantity', type: 'number', min: 1 },
        { name: 'unit', placeholder: 'Unit (kg, pcs, etc)', type: 'text' },
      ],
      buttons: [
        { text: 'Cancel', role: 'cancel' },
        {
          text: 'Next: Pick Category',
          handler: (data) => {
            if (!data.custom_name) return false;
            this.pickCategory(data);
            return true;
          },
        },
      ],
    });
    await alert.present();
  }

  async pickCategory(itemData: any) {
    const buttons = this.categories.map(cat => ({
      text: `${cat.emoji} ${cat.label}`,
      handler: () => {
        this.api.addPantryItem({
          custom_name: itemData.custom_name,
          quantity: itemData.quantity || 1,
          unit: itemData.unit || 'item',
          category: cat.value,
        }).subscribe(() => this.load());
      },
    }));
    buttons.push({ text: 'Cancel', handler: () => {} });

    const sheet = await this.actionSheetCtrl.create({
      header: 'Choose Category',
      buttons,
    });
    await sheet.present();
  }

  async editItem(item: any) {
    const alert = await this.alertCtrl.create({
      header: 'Edit Item',
      inputs: [
        { name: 'custom_name', placeholder: 'Item name', type: 'text', value: item.name || item.custom_name },
        { name: 'quantity', placeholder: 'Quantity', type: 'number', value: item.quantity },
        { name: 'unit', placeholder: 'Unit', type: 'text', value: item.unit },
      ],
      buttons: [
        { text: 'Cancel', role: 'cancel' },
        {
          text: 'Change Category',
          handler: (data) => {
            this.changeCategory(item.id, data);
            return true;
          },
        },
        {
          text: 'Save',
          handler: (data) => {
            this.api.updatePantryItem(item.id, {
              custom_name: data.custom_name,
              quantity: data.quantity,
              unit: data.unit,
              category: item.category,
            }).subscribe(() => this.load());
          },
        },
      ],
    });
    await alert.present();
  }

  async changeCategory(itemId: number, pendingData?: any) {
    const buttons = this.categories.map(cat => ({
      text: `${cat.emoji} ${cat.label}`,
      handler: () => {
        const payload: any = { category: cat.value };
        if (pendingData) {
          payload.custom_name = pendingData.custom_name;
          payload.quantity = pendingData.quantity;
          payload.unit = pendingData.unit;
        }
        this.api.updatePantryItem(itemId, payload).subscribe(() => this.load());
      },
    }));
    buttons.push({ text: 'Cancel', handler: () => {} });

    const sheet = await this.actionSheetCtrl.create({
      header: 'Choose Category',
      buttons,
    });
    await sheet.present();
  }

  deleteItem(id: number) {
    this.api.deletePantryItem(id).subscribe(() => this.load());
  }

  getCategoryEmoji(cat: string): string {
    if (this.categoryMap[cat]) return this.categoryMap[cat].emoji;
    const map: Record<string, string> = {
      fruit: '🍎', vegetable: '🥦', dairy: '🧀', milk: '🥛',
      protein: '🥩', poultry: '🍗', seafood: '🐟', grain: '🌾',
      bread: '🍞', snacks: '🍪', beverages: '🥤', condiments: '🧂',
      frozen: '🧊', canned: '🥫', eggs: '🥚', nuts: '🥜',
      oil: '🫒', spices: '🌶️', sweets: '🍫', produce: '🥬',
      other: '📦',
    };
    return map[cat] || '📦';
  }
}
