import { Component, OnInit } from '@angular/core';
import { PermissionsService } from './services/permissions.service';

@Component({
  selector: 'app-root',
  templateUrl: 'app.component.html',
  styleUrls: ['app.component.scss'],
  standalone: false,
})
export class AppComponent implements OnInit {
  constructor(private permissions: PermissionsService) {}

  ngOnInit() {
    setTimeout(() => this.permissions.requestNotifications(), 3000);
  }
}
