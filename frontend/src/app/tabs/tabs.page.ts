import { Component } from '@angular/core';
import { FoodSheetComponent } from '../shared/food-sheet.component';
import { UiService } from '../services/ui.service';

@Component({
  selector: 'app-tabs',
  templateUrl: './tabs.page.html',
  styles: `
    .add {
      display: grid;
      place-items: center;
      flex: none;
      width: 54px;
      height: 54px;
      margin: 0 8px;
      border-radius: 18px;
      background: var(--accent);
      color: var(--on-accent);
      font-size: 28px;
    }
  `,
  standalone: false,
})
export class TabsPage {
  constructor(private ui: UiService) {}

  addFood() { this.ui.openSheet(FoodSheetComponent); }
}
