import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { AlertController, ActionSheetController } from '@ionic/angular';
import { ApiService } from '../services/api.service';

@Component({
  selector: 'app-dashboard',
  templateUrl: './dashboard.page.html',
  styleUrls: ['./dashboard.page.scss'],
  standalone: false,
})
export class DashboardPage implements OnInit {
  Math = Math;
  today: any = { totals: { calories: 0, protein: 0, carbs: 0, fat: 0, fiber: 0 }, meals: [] };
  targets: any = { calories: 2000, protein: 150, carbs: 200, fat: 67, fiber: 30 };
  weekData: any[] = [];
  recovery: any = null;
  profile: any = {};

  constructor(private api: ApiService, private alertCtrl: AlertController, private actionSheetCtrl: ActionSheetController, private cdr: ChangeDetectorRef) {}

  ngOnInit() { this.load(); }

  ionViewWillEnter() { this.load(); }

  load() {
    this.api.getTodaySummary().subscribe(d => { this.today = d; this.cdr.detectChanges(); });
    this.api.getDailyTargets().subscribe(t => { this.targets = t; this.cdr.detectChanges(); });
    this.api.getWeekSummary().subscribe(w => { this.weekData = w; this.cdr.detectChanges(); });
    this.api.getProfile().subscribe(p => { this.profile = p; this.cdr.detectChanges(); });
    this.api.getRecoveryTips().subscribe(r => { this.recovery = r; this.cdr.detectChanges(); });
  }

  pct(current: number, target: number): number {
    if (!target) return 0;
    return Math.round((current / target) * 100);
  }

  async logMeal() {
    const alert = await this.alertCtrl.create({
      header: 'Log Food',
      inputs: [
        { name: 'food_name', placeholder: 'Food name', type: 'text' },
        { name: 'calories', placeholder: 'Calories', type: 'number' },
        { name: 'protein', placeholder: 'Protein (g)', type: 'number' },
        { name: 'carbs', placeholder: 'Carbs (g)', type: 'number' },
        { name: 'fat', placeholder: 'Fat (g)', type: 'number' },
      ],
      buttons: [
        { text: 'Cancel', role: 'cancel' },
        {
          text: 'Log',
          handler: (data) => {
            const today = new Date().toISOString().split('T')[0];
            this.api.logNutrition({
              date: today,
              meal_type: 'snack',
              food_name: data.food_name,
              calories: +data.calories || 0,
              protein: +data.protein || 0,
              carbs: +data.carbs || 0,
              fat: +data.fat || 0,
            }).subscribe(() => this.load());
          },
        },
      ],
    });
    await alert.present();
  }

  async editMeal(meal: any) {
    const sheet = await this.actionSheetCtrl.create({
      header: meal.food_name,
      buttons: [
        {
          text: 'Edit',
          icon: 'create-outline',
          handler: () => { this.showEditAlert(meal); },
        },
        {
          text: 'Delete',
          icon: 'trash-outline',
          role: 'destructive',
          handler: () => { this.api.deleteMeal(meal.id).subscribe(() => this.load()); },
        },
        { text: 'Cancel', role: 'cancel' },
      ],
    });
    await sheet.present();
  }

  async showEditAlert(meal: any) {
    const mealTypes = ['breakfast', 'lunch', 'dinner', 'snack'];
    const alert = await this.alertCtrl.create({
      header: 'Edit Meal',
      inputs: [
        { name: 'food_name', placeholder: 'Food name', type: 'text', value: meal.food_name },
        { name: 'calories', placeholder: 'Calories', type: 'number', value: meal.calories },
        { name: 'protein', placeholder: 'Protein (g)', type: 'number', value: meal.protein },
        { name: 'carbs', placeholder: 'Carbs (g)', type: 'number', value: meal.carbs },
        { name: 'fat', placeholder: 'Fat (g)', type: 'number', value: meal.fat },
      ],
      buttons: [
        { text: 'Cancel', role: 'cancel' },
        {
          text: 'Change Type',
          handler: (data) => {
            this.pickMealType(meal.id, data);
            return true;
          },
        },
        {
          text: 'Save',
          handler: (data) => {
            this.api.updateMeal(meal.id, {
              food_name: data.food_name,
              calories: +data.calories || 0,
              protein: +data.protein || 0,
              carbs: +data.carbs || 0,
              fat: +data.fat || 0,
            }).subscribe(() => this.load());
          },
        },
      ],
    });
    await alert.present();
  }

  async pickMealType(mealId: number, pendingData: any) {
    const sheet = await this.actionSheetCtrl.create({
      header: 'Meal Type',
      buttons: [
        { text: '🌅 Breakfast', handler: () => this.saveMealWithType(mealId, pendingData, 'breakfast') },
        { text: '☀️ Lunch', handler: () => this.saveMealWithType(mealId, pendingData, 'lunch') },
        { text: '🌙 Dinner', handler: () => this.saveMealWithType(mealId, pendingData, 'dinner') },
        { text: '🍿 Snack', handler: () => this.saveMealWithType(mealId, pendingData, 'snack') },
        { text: 'Cancel', role: 'cancel' },
      ],
    });
    await sheet.present();
  }

  async logDrink() {
    const sheet = await this.actionSheetCtrl.create({
      header: 'What did you drink?',
      buttons: [
        { text: '🍺 Beer', handler: () => this.confirmDrink('beer') },
        { text: '🍷 Wine', handler: () => this.confirmDrink('wine') },
        { text: '🥃 Spirits/Liquor', handler: () => this.confirmDrink('spirits') },
        { text: '🍹 Cocktail', handler: () => this.confirmDrink('cocktail') },
        { text: '🍶 Other', handler: () => this.confirmDrink('other') },
        { text: 'Cancel', role: 'cancel' },
      ],
    });
    await sheet.present();
  }

  async confirmDrink(drinkType: string) {
    const alert = await this.alertCtrl.create({
      header: 'How many?',
      inputs: [{ name: 'quantity', type: 'number', value: '1', min: 1, max: 20 }],
      buttons: [
        { text: 'Cancel', role: 'cancel' },
        {
          text: 'Log',
          handler: (data) => {
            this.api.logDrink({ drink_type: drinkType, quantity: +data.quantity || 1 }).subscribe(() => this.load());
          },
        },
      ],
    });
    await alert.present();
  }

  saveMealWithType(mealId: number, data: any, mealType: string) {
    this.api.updateMeal(mealId, {
      food_name: data.food_name,
      calories: +data.calories || 0,
      protein: +data.protein || 0,
      carbs: +data.carbs || 0,
      fat: +data.fat || 0,
      meal_type: mealType,
    }).subscribe(() => this.load());
  }
}
