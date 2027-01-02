import { Component, OnInit, signal } from '@angular/core';
import { HttpErrorResponse } from '@angular/common/http';
import { ActivatedRoute, Router } from '@angular/router';
import { ApiService } from '../services/api.service';
import { UiService } from '../services/ui.service';

@Component({ selector: 'app-login', templateUrl: './login.page.html', standalone: false })
export class LoginPage implements OnInit {
  readonly error = signal('');
  readonly busy = signal(false);
  username = '';
  password = '';
  showPassword = false;

  constructor(private api: ApiService, private ui: UiService, private router: Router, private route: ActivatedRoute) {}

  ngOnInit() {
    if (this.route.snapshot.queryParamMap.has('offline')) this.error.set("Can't reach NutriScan. Check your connection and try again.");
  }

  login() {
    if (!this.username || !this.password || this.busy()) return;
    this.error.set('');
    this.busy.set(true);
    this.api.login({ username: this.username.trim(), password: this.password }).subscribe({
      next: () => { this.password = ''; this.busy.set(false); this.router.navigate(['/tabs/today'], { replaceUrl: true }); },
      error: (e: HttpErrorResponse) => {
        this.busy.set(false);
        this.error.set(e.status === 401 ? "That username and password don't match." : this.ui.errorText(e));
      },
    });
  }
}
