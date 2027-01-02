import { Component, signal } from '@angular/core';
import { Router } from '@angular/router';
import { Profile } from '../models';
import { ApiService } from '../services/api.service';
import { UiService } from '../services/ui.service';
import { ACTIVITY, GENDERS, GOALS } from '../shared/choices';

/** Three short questions after signing up, so the first day already has a personal target. */
@Component({ selector: 'app-setup', templateUrl: './setup.page.html', styleUrls: ['./setup.page.scss'], standalone: false })
export class SetupPage {
  readonly genders = GENDERS;
  readonly goals = GOALS;
  readonly activity = ACTIVITY;
  readonly step = signal(1);
  readonly busy = signal(false);
  profile: Partial<Profile> = { gender: '', goal: 'maintain', activity_level: 'light' };

  constructor(private api: ApiService, private ui: UiService, private router: Router) {}

  next() {
    if (this.step() === 1) { this.step.set(2); return; }
    const { age, height_cm, weight_kg, gender, goal, activity_level } = this.profile;
    this.busy.set(true);
    this.api.updateProfile({
      gender, goal, activity_level, age: age || null, height_cm: height_cm || null, weight_kg: weight_kg || null,
    }).subscribe({
      next: () => { this.busy.set(false); this.finish(); },
      error: e => { this.busy.set(false); this.ui.fail(e); },
    });
  }

  finish() { this.router.navigate(['/tabs/today'], { replaceUrl: true }); }
}
