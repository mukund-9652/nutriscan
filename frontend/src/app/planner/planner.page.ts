import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { ApiService } from '../services/api.service';

@Component({
  selector: 'app-planner',
  templateUrl: './planner.page.html',
  styleUrls: ['./planner.page.scss'],
  standalone: false,
})
export class PlannerPage implements OnInit {
  plans: any[] = [];
  currentPlan: any = null;
  groceryList: any[] = [];
  generating = false;
  error = '';
  showGrocery = false;

  constructor(private api: ApiService, private cdr: ChangeDetectorRef) {}

  ngOnInit() { this.loadPlans(); }

  loadPlans() {
    this.api.getPlans().subscribe(plans => {
      this.plans = plans;
      if (plans.length) this.loadPlan(plans[0].id);
    });
  }

  loadPlan(id: number) {
    this.api.getPlan(id).subscribe(plan => { this.currentPlan = plan; this.cdr.detectChanges(); });
    this.api.getGroceryList(id).subscribe(list => { this.groceryList = list; this.cdr.detectChanges(); });
  }

  generate() {
    this.generating = true;
    this.error = '';
    this.api.generatePlan().subscribe({
      next: (plan) => { this.currentPlan = plan; this.generating = false; this.cdr.detectChanges(); this.loadPlans(); },
      error: (err) => { this.error = err.error?.error || 'Failed to generate plan. Is Ollama running?'; this.generating = false; this.cdr.detectChanges(); },
    });
  }

  getMealEmoji(type: string): string {
    const map: Record<string, string> = { breakfast: '🌅', lunch: '☀️', dinner: '🌙', snacks: '🍿' };
    return map[type] || '🍽️';
  }

  toggleGrocery(id: number) {
    this.api.toggleGrocery(id).subscribe(() => {
      if (this.currentPlan) this.api.getGroceryList(this.currentPlan.id).subscribe(list => { this.groceryList = list; this.cdr.detectChanges(); });
    });
  }
}
