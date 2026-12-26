import { Component } from '@angular/core';
import { Router } from '@angular/router';
import { ApiService } from '../services/api.service';

@Component({
  selector: 'app-login',
  templateUrl: './login.page.html',
  styleUrls: ['./login.page.scss'],
  standalone: false,
})
export class LoginPage {
  username = '';
  password = '';
  error = '';

  constructor(private api: ApiService, private router: Router) {}

  ngOnInit() { this.api.fetchCsrf().subscribe(); }

  login() {
    this.error = '';
    this.api.login({ username: this.username, password: this.password }).subscribe({
      next: () => this.router.navigate(['/tabs']),
      error: () => this.error = 'Invalid username or password',
    });
  }
}
