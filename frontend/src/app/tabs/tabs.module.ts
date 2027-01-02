import { NgModule } from '@angular/core';
import { RouterModule } from '@angular/router';
import { SharedModule } from '../shared/shared.module';
import { PantryPage } from '../pantry/pantry.page';
import { PlannerPage } from '../planner/planner.page';
import { ProfilePage } from '../profile/profile.page';
import { ScannerPage } from '../scanner/scanner.page';
import { TodayPage } from '../today/today.page';
import { TabsPage } from './tabs.page';

@NgModule({
  imports: [
    SharedModule,
    RouterModule.forChild([{
      path: '',
      component: TabsPage,
      children: [
        { path: 'today', component: TodayPage },
        { path: 'pantry', component: PantryPage },
        { path: 'scan', component: ScannerPage },
        { path: 'plan', component: PlannerPage },
        { path: 'you', component: ProfilePage },
        { path: '**', redirectTo: 'today' },
      ],
    }]),
  ],
  declarations: [TabsPage, TodayPage, PantryPage, ScannerPage, PlannerPage, ProfilePage],
})
export class TabsPageModule {}
