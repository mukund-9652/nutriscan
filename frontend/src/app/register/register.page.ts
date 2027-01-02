import { Component, signal } from '@angular/core';
import { Router } from '@angular/router';
import { ApiService } from '../services/api.service';
import { UiService } from '../services/ui.service';

@Component({ selector: 'app-register', templateUrl: './register.page.html', standalone: false })
export class RegisterPage {
  readonly error = signal('');
  readonly busy = signal(false);
  username = '';
  email = '';
  password = '';
  showPassword = false;

  constructor(private api: ApiService, private ui: UiService, private router: Router) {}

  ready() { return this.username.trim() && this.email.trim() && this.password.length >= 8 && !this.busy(); }

  register() {
    if (!this.ready()) return;
    this.error.set('');
    this.busy.set(true);
    this.api.register({ username: this.username.trim(), email: this.email.trim(), password: this.password }).subscribe({
      next: () => { this.busy.set(false); this.router.navigate(['/setup'], { replaceUrl: true }); },
      error: e => { this.busy.set(false); this.error.set(this.ui.errorText(e)); },
    });
  }
}
