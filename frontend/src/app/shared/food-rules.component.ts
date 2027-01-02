import { Component, OnInit, signal } from '@angular/core';
import { Observable, forkJoin } from 'rxjs';
import { ApiService } from '../services/api.service';
import { UiService } from '../services/ui.service';
import { ALLERGENS, DIETS } from './choices';

/** Allergies and diet as chips. Used in the setup and in the profile. */
@Component({
  selector: 'app-food-rules',
  standalone: false,
  template: `
    <h2 id="allergies">I'm allergic to</h2>
    <p class="muted small hint">Checked on every scan, photo and meal idea.</p>
    <div class="chips" role="group" aria-labelledby="allergies">
      @for (a of allergens; track a.value) {
        <button class="chip stop" [class.on]="allergies().has(a.value)" [attr.aria-pressed]="allergies().has(a.value)"
                [disabled]="!ready()" (click)="toggleAllergy(a.value)">{{ a.label }}</button>
      }
    </div>

    <h2 id="diet" class="second">My diet</h2>
    <div class="chips" role="group" aria-labelledby="diet">
      @for (d of diets; track d.value) {
        <button class="chip" [class.on]="restrictions().has(d.value)" [attr.aria-pressed]="restrictions().has(d.value)"
                [disabled]="!ready()" (click)="toggleDiet(d.value)">{{ d.label }}</button>
      }
    </div>
  `,
  styles: `.hint { margin: 4px 0 12px; } .second { margin: 26px 0 12px; }`,
})
export class FoodRulesComponent implements OnInit {
  readonly allergens = ALLERGENS;
  readonly diets = DIETS;
  readonly allergies = signal(new Map<string, number>());
  readonly restrictions = signal(new Map<string, number>());
  readonly ready = signal(false);

  constructor(private api: ApiService, private ui: UiService) {}

  ngOnInit() {
    forkJoin([this.api.getAllergies(), this.api.getRestrictions()]).subscribe({
      next: ([allergies, restrictions]) => {
        this.allergies.set(new Map(allergies.map(a => [a.allergen, a.id])));
        this.restrictions.set(new Map(restrictions.map(r => [r.restriction, r.id])));
        this.ready.set(true);
      },
      error: e => this.ui.fail(e),
    });
  }

  toggleAllergy(value: string) {
    const id = this.allergies().get(value);
    const change = id ? this.api.deleteAllergy(id) : this.api.addAllergy(value);
    this.save(change, () => this.api.getAllergies().subscribe(
      all => this.allergies.set(new Map(all.map(a => [a.allergen, a.id])))));
  }

  toggleDiet(value: string) {
    const id = this.restrictions().get(value);
    const change = id ? this.api.deleteRestriction(id) : this.api.addRestriction(value);
    this.save(change, () => this.api.getRestrictions().subscribe(
      all => this.restrictions.set(new Map(all.map(r => [r.restriction, r.id])))));
  }

  // The chip changes only once it is saved, so the page never shows a rule that isn't there
  private save(change: Observable<unknown>, reload: () => void) {
    this.ready.set(false);
    change.subscribe({
      next: () => { reload(); this.ready.set(true); },
      error: e => { this.ready.set(true); this.ui.fail(e); },
    });
  }
}
