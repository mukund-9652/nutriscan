import { Component } from '@angular/core';
import { UiService } from './services/ui.service';

@Component({ selector: 'app-root', templateUrl: 'app.component.html', standalone: false })
export class AppComponent {
  constructor(readonly ui: UiService) {}
}
