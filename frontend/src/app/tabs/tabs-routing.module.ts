import { NgModule } from '@angular/core';
import { Routes, RouterModule } from '@angular/router';
import { TabsPage } from './tabs.page';

const routes: Routes = [
  {
    path: '',
    component: TabsPage,
    children: [
      { path: 'scanner', loadChildren: () => import('../scanner/scanner.module').then(m => m.ScannerPageModule) },
      { path: 'pantry', loadChildren: () => import('../pantry/pantry.module').then(m => m.PantryPageModule) },
      { path: 'planner', loadChildren: () => import('../planner/planner.module').then(m => m.PlannerPageModule) },
      { path: 'dashboard', loadChildren: () => import('../dashboard/dashboard.module').then(m => m.DashboardPageModule) },
      { path: 'profile', loadChildren: () => import('../profile/profile.module').then(m => m.ProfilePageModule) },
      { path: '', redirectTo: 'scanner', pathMatch: 'full' },
    ],
  },
];

@NgModule({
  imports: [RouterModule.forChild(routes)],
  exports: [RouterModule],
})
export class TabsPageRoutingModule {}
