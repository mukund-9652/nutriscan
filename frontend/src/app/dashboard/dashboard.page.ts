import { Component, OnInit } from '@angular/core';
import { AlertController } from '@ionic/angular';
import { ApiService } from '../services/api.service';

@Component({
  selector: 'app-dashboard',
  templateUrl: './dashboard.page.html',
  styleUrls: ['./dashboard.page.scss'],
  standalone: false,
})
export class DashboardPage implements OnInit {
  today: any = { totals: { calories: 0, protein: 0, carbs: 0, fat: 0, fiber: 0 }, meals: [] };
  targets: any = { calories: 2000, protein: 150, carbs: 200, fat: 67, fiber: 30 };
  weekData: any[] = [];

  constructor(private api: ApiService, private alertCtrl: AlertController) {}

  ngOnInit() { this.load(); }

  ionViewWillEnter() { this.load(); }

  load() {
    this.api.getTodaySummary().subscribe(d => this.today = d);
    this.api.getDailyTargets().subscribe(t => this.targets = t);
    this.api.getWeekSummary().subscribe(w => this.weekData = w);
  }

  pct(current: number, target: number): number {
    return Math.min(Math.round((current / target) * 100), 100);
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
}
