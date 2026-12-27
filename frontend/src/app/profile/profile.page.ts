import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { Router } from '@angular/router';
import { ApiService } from '../services/api.service';

@Component({
  selector: 'app-profile',
  templateUrl: './profile.page.html',
  styleUrls: ['./profile.page.scss'],
  standalone: false,
})
export class ProfilePage implements OnInit {
  profile: any = {};
  allergies: any[] = [];
  restrictions: any[] = [];
  newAllergen = '';
  newRestriction = '';

  allergenOptions = ['peanuts', 'tree_nuts', 'milk', 'eggs', 'wheat', 'soy', 'fish', 'shellfish', 'sesame'];
  restrictionOptions = ['vegan', 'vegetarian', 'keto', 'diabetic', 'halal', 'kosher', 'lactose_free', 'gluten_free'];
  goalOptions = [{value: 'lose', label: 'Lose Weight'}, {value: 'gain', label: 'Gain Muscle'}, {value: 'maintain', label: 'Maintain'}];
  activityOptions = [
    {value: 'sedentary', label: 'Sedentary'}, {value: 'light', label: 'Light'},
    {value: 'moderate', label: 'Moderate'}, {value: 'active', label: 'Active'}, {value: 'extra', label: 'Extra Active'},
  ];

  constructor(private api: ApiService, private router: Router, private cdr: ChangeDetectorRef) {}

  ngOnInit() { this.load(); }

  ionViewWillEnter() { this.load(); }

  load() {
    this.api.getProfile().subscribe(p => { this.profile = p; this.cdr.detectChanges(); });
    this.api.getAllergies().subscribe(a => { this.allergies = a; this.cdr.detectChanges(); });
    this.api.getRestrictions().subscribe(r => { this.restrictions = r; this.cdr.detectChanges(); });
  }

  saveProfile() {
    this.api.updateProfile(this.profile).subscribe(p => this.profile = p);
  }

  addAllergy() {
    if (!this.newAllergen) return;
    this.api.addAllergy({ allergen: this.newAllergen }).subscribe(() => {
      this.newAllergen = '';
      this.api.getAllergies().subscribe(a => this.allergies = a);
    });
  }

  removeAllergy(id: number) {
    this.api.deleteAllergy(id).subscribe(() => this.api.getAllergies().subscribe(a => this.allergies = a));
  }

  addRestriction() {
    if (!this.newRestriction) return;
    this.api.addRestriction({ restriction: this.newRestriction }).subscribe(() => {
      this.newRestriction = '';
      this.api.getRestrictions().subscribe(r => this.restrictions = r);
    });
  }

  removeRestriction(id: number) {
    this.api.deleteRestriction(id).subscribe(() => this.api.getRestrictions().subscribe(r => this.restrictions = r));
  }

  logout() {
    this.api.logout().subscribe(() => this.router.navigate(['/login']));
  }
}
