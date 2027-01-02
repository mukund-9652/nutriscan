import { Component, signal } from '@angular/core';
import { Router } from '@angular/router';
import { Profile } from '../models';
import { ApiService } from '../services/api.service';
import { RemindersService } from '../services/reminders.service';
import { UiService } from '../services/ui.service';
import { ACTIVITY, GENDERS, GOALS } from '../shared/choices';

@Component({ selector: 'app-profile', templateUrl: './profile.page.html', styleUrls: ['./profile.page.scss'], standalone: false })
export class ProfilePage {
  readonly genders = GENDERS;
  readonly goals = GOALS;
  readonly activity = ACTIVITY;
  readonly health = [
    { key: 'has_diabetes', label: 'Diabetes', note: 'Warns about sugar' },
    { key: 'has_hypertension', label: 'High blood pressure', note: 'Warns about salt' },
    { key: 'has_cholesterol', label: 'High cholesterol', note: 'Warns about saturated fat' },
    { key: 'drinks_alcohol', label: 'I drink alcohol', note: 'Adds drinks, and tips for the day after' },
    { key: 'smokes', label: 'I smoke', note: '' },
  ] as const;
  readonly often = {
    has_diabetes: { key: 'diabetes_type', options: [{ value: 'type1', label: 'Type 1' }, { value: 'type2', label: 'Type 2' }, { value: 'pre', label: 'Pre-diabetes' }] },
    drinks_alcohol: { key: 'drinking_frequency', options: [{ value: 'social', label: 'Once or twice a month' }, { value: 'weekly', label: 'Weekly' }, { value: 'frequent', label: '3+ a week' }, { value: 'daily', label: 'Daily' }] },
    smokes: { key: 'smoking_frequency', options: [{ value: 'occasional', label: 'Sometimes' }, { value: 'daily', label: 'Daily' }, { value: 'heavy', label: '10+ a day' }] },
  } as const;

  readonly profile = signal<Profile | null>(null);
  readonly error = signal('');
  readonly remind = signal(false);

  constructor(private api: ApiService, private ui: UiService, private router: Router, readonly reminders: RemindersService) {}

  ionViewWillEnter() { this.remind.set(this.reminders.on); this.load(); }

  load() {
    this.error.set('');
    this.api.getProfile().subscribe({ next: p => this.profile.set(p), error: e => this.error.set(this.ui.errorText(e)) });
  }

  details(key: string) { return this.often[key as keyof typeof this.often]; }

  /** Saves one change at once. If it fails, the page goes back to what is really saved. */
  save(changes: Partial<Profile>) {
    this.api.updateProfile(changes).subscribe({
      next: p => { this.profile.set(p); this.ui.say('Saved'); },
      error: e => { this.ui.fail(e); this.load(); },
    });
  }

  saveOne(key: keyof Profile, value: string | boolean) {
    if (this.profile()?.[key] !== value) this.save({ [key]: value });
  }

  saveNumber(key: 'age' | 'height_cm' | 'weight_kg', input: HTMLInputElement) {
    if (input.checkValidity()) { this.save({ [key]: input.value ? +input.value : null }); return; }
    this.ui.say(`Enter a number from ${input.min} to ${input.max}`);
    input.value = String(this.profile()?.[key] ?? '');
  }

  async toggleReminders(on: boolean) {
    if (!on) { await this.reminders.turnOff(); this.remind.set(false); return; }
    this.api.getPantry().subscribe({
      next: async items => {
        const allowed = await this.reminders.turnOn(items);
        this.remind.set(allowed);
        this.ui.say(allowed ? "You'll hear from us the morning before" : "Notifications are off for NutriScan. Turn them on in your phone's settings.");
      },
      error: e => { this.remind.set(false); this.ui.fail(e); },
    });
  }

  async logout() {
    if (!await this.ui.confirm('Log out?', 'Your food and plans stay saved.', 'Log out')) return;
    await this.reminders.turnOff().catch(() => {});
    this.api.logout().subscribe({
      // A full start, so nothing of this person stays on the pages
      next: () => this.router.navigate(['/login'], { replaceUrl: true }).then(() => location.reload()),
      error: e => this.ui.fail(e),
    });
  }
}
