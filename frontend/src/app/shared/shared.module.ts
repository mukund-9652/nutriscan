import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { IonicModule } from '@ionic/angular/lazy';
import { FoodRulesComponent } from './food-rules.component';
import { FoodSheetComponent } from './food-sheet.component';
import { PantrySheetComponent } from './pantry-sheet.component';

@NgModule({
  imports: [CommonModule, FormsModule, IonicModule],
  declarations: [FoodRulesComponent, FoodSheetComponent, PantrySheetComponent],
  exports: [CommonModule, FormsModule, IonicModule, FoodRulesComponent],
})
export class SharedModule {}
