import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../environments/environment';
import { isoDay } from '../dates';
import {
  Category, Day, Food, Grocery, Meal, MealType, PantryItem, Plan, Product, Profile, Recovery, Slot, Targets, Today,
} from '../models';

@Injectable({ providedIn: 'root' })
export class ApiService {
  private url = environment.apiUrl;

  constructor(private http: HttpClient) {}

  private get<T>(path: string) { return this.http.get<T>(this.url + path, { withCredentials: true }); }
  private post<T>(path: string, data: object = {}) { return this.http.post<T>(this.url + path, data, { withCredentials: true }); }
  private put<T>(path: string, data: object = {}) { return this.http.put<T>(this.url + path, data, { withCredentials: true }); }
  private delete(path: string) { return this.http.delete<void>(this.url + path, { withCredentials: true }); }

  // Account
  register(data: object) { return this.post('/auth/register/', data); }
  login(data: object) { return this.post('/auth/login/', data); }
  logout() { return this.post('/auth/logout/'); }
  me() { return this.get<{ username: string }>('/auth/me/'); }

  // Profile
  getProfile() { return this.get<Profile>('/auth/profile/'); }
  updateProfile(changes: Partial<Profile>) { return this.put<Profile>('/auth/profile/', changes); }
  getAllergies() { return this.get<{ id: number; allergen: string }[]>('/auth/profile/allergies/'); }
  addAllergy(allergen: string) { return this.post<{ id: number; allergen: string }>('/auth/profile/allergies/', { allergen }); }
  deleteAllergy(id: number) { return this.delete(`/auth/profile/allergies/${id}/`); }
  getRestrictions() { return this.get<{ id: number; restriction: string }[]>('/auth/profile/restrictions/'); }
  addRestriction(restriction: string) { return this.post<{ id: number; restriction: string }>('/auth/profile/restrictions/', { restriction }); }
  deleteRestriction(id: number) { return this.delete(`/auth/profile/restrictions/${id}/`); }

  // Products
  scanProduct(barcode: string) { return this.get<Product>(`/products/scan/${encodeURIComponent(barcode)}/`); }

  // Pantry
  getPantry() { return this.get<PantryItem[]>('/pantry/'); }
  addPantryItem(item: Partial<PantryItem>) { return this.post<PantryItem>('/pantry/', item); }
  updatePantryItem(id: number, item: Partial<PantryItem>) { return this.put<PantryItem>(`/pantry/${id}/`, item); }
  deletePantryItem(id: number) { return this.delete(`/pantry/${id}/`); }
  getCategories() { return this.get<Category[]>('/pantry/categories/'); }

  // Plan
  generatePlan() { return this.post<Plan>('/planner/generate/', { date: isoDay() }); }
  getPlans() { return this.get<{ id: number; week_start: string }[]>('/planner/plans/'); }
  getPlan(id: number) { return this.get<Plan>(`/planner/plans/${id}/`); }
  swapMeal(planId: number, day: number, slot: Slot) { return this.post<Plan>(`/planner/plans/${planId}/swap/`, { day, slot, date: isoDay() }); }
  suggestMeals(meal_type: MealType) { return this.post<{ ideas: Food[] }>('/planner/suggest/', { meal_type, date: isoDay() }); }
  getGroceryList(planId: number) { return this.get<Grocery[]>(`/planner/plans/${planId}/grocery-list/`); }
  toggleGrocery(id: number) { return this.put<Grocery>(`/planner/grocery/${id}/toggle/`); }

  // Food eaten
  logMeals(meals: Omit<Meal, 'id'>[]) { return this.post<Meal[]>('/dashboard/log/', meals); }
  updateMeal(id: number, meal: Partial<Meal>) { return this.put<Meal>(`/dashboard/log/${id}/`, meal); }
  deleteMeal(id: number) { return this.delete(`/dashboard/log/${id}/`); }
  getToday() { return this.get<Today>(`/dashboard/today/?date=${isoDay()}`); }
  getWeek() { return this.get<Day[]>(`/dashboard/week/?date=${isoDay()}`); }
  getTargets() { return this.get<Targets>('/dashboard/targets/'); }
  getRecentFoods() { return this.get<Meal[]>('/dashboard/recent/'); }
  estimate(what: { description?: string; image?: string }) { return this.post<{ items: Food[]; source: string }>('/dashboard/estimate/', what); }

  // Drinks
  logDrink(drink_type: string, quantity: number) { return this.post('/auth/drinks/', { drink_type, quantity }); }
  getRecovery() { return this.get<Recovery>('/auth/drinks/recovery/'); }
}
