import { Component } from '@angular/core';
import { Router } from '@angular/router';
import { ApiService } from '../services/api.service';

@Component({
  selector: 'app-register',
  templateUrl: './register.page.html',
  styleUrls: ['./register.page.scss'],
  standalone: false,
})
export class RegisterPage {
  username = '';
  email = '';
  password = '';
  error = '';

  constructor(private api: ApiService, private router: Router) {}

  register() {
    this.error = '';
    this.api.register({ username: this.username, email: this.email, password: this.password }).subscribe({
      next: () => this.router.navigate(['/tabs']),
      error: (err: any) => this.error = err.error?.username?.[0] || err.error?.password?.[0] || 'Registration failed',
    });
  }
}
