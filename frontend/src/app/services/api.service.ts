import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../environments/environment';

@Injectable({ providedIn: 'root' })
export class ApiService {
  private url = environment.apiUrl;

  constructor(private http: HttpClient) {}

  fetchCsrf() { return this.http.get(`${this.url}/csrf/`, { withCredentials: true }); }

  // Auth
  register(data: any) { return this.http.post(`${this.url}/auth/register/`, data, { withCredentials: true }); }
  login(data: any) { return this.http.post(`${this.url}/auth/login/`, data, { withCredentials: true }); }
  logout() { return this.http.post(`${this.url}/auth/logout/`, {}, { withCredentials: true }); }
  me() { return this.http.get<any>(`${this.url}/auth/me/`, { withCredentials: true }); }

  // Profile
  getProfile() { return this.http.get<any>(`${this.url}/auth/profile/`, { withCredentials: true }); }
  updateProfile(data: any) { return this.http.put<any>(`${this.url}/auth/profile/`, data, { withCredentials: true }); }
  getAllergies() { return this.http.get<any[]>(`${this.url}/auth/profile/allergies/`, { withCredentials: true }); }
  addAllergy(data: any) { return this.http.post(`${this.url}/auth/profile/allergies/`, data, { withCredentials: true }); }
  deleteAllergy(id: number) { return this.http.delete(`${this.url}/auth/profile/allergies/${id}/`, { withCredentials: true }); }
  getRestrictions() { return this.http.get<any[]>(`${this.url}/auth/profile/restrictions/`, { withCredentials: true }); }
  addRestriction(data: any) { return this.http.post(`${this.url}/auth/profile/restrictions/`, data, { withCredentials: true }); }
  deleteRestriction(id: number) { return this.http.delete(`${this.url}/auth/profile/restrictions/${id}/`, { withCredentials: true }); }

  // Products
  scanProduct(barcode: string) { return this.http.get<any>(`${this.url}/products/scan/${barcode}/`, { withCredentials: true }); }
  searchProducts(q: string) { return this.http.get<any[]>(`${this.url}/products/search/?q=${q}`, { withCredentials: true }); }

  // Pantry
  getPantry() { return this.http.get<any[]>(`${this.url}/pantry/`, { withCredentials: true }); }
  addPantryItem(data: any) { return this.http.post(`${this.url}/pantry/`, data, { withCredentials: true }); }
  updatePantryItem(id: number, data: any) { return this.http.put(`${this.url}/pantry/${id}/`, data, { withCredentials: true }); }
  deletePantryItem(id: number) { return this.http.delete(`${this.url}/pantry/${id}/`, { withCredentials: true }); }
  getExpiringItems() { return this.http.get<any[]>(`${this.url}/pantry/expiring/`, { withCredentials: true }); }
  getCategories() { return this.http.get<any[]>(`${this.url}/pantry/categories/`, { withCredentials: true }); }

  // Planner
  generatePlan() { return this.http.post<any>(`${this.url}/planner/generate/`, {}, { withCredentials: true }); }
  getPlans() { return this.http.get<any[]>(`${this.url}/planner/plans/`, { withCredentials: true }); }
  getPlan(id: number) { return this.http.get<any>(`${this.url}/planner/plans/${id}/`, { withCredentials: true }); }
  getGroceryList(planId: number) { return this.http.get<any[]>(`${this.url}/planner/plans/${planId}/grocery-list/`, { withCredentials: true }); }
  toggleGrocery(id: number) { return this.http.put(`${this.url}/planner/grocery/${id}/toggle/`, {}, { withCredentials: true }); }

  // Dashboard
  logNutrition(data: any) { return this.http.post(`${this.url}/dashboard/log/`, data, { withCredentials: true }); }
  updateMeal(id: number, data: any) { return this.http.put(`${this.url}/dashboard/log/${id}/`, data, { withCredentials: true }); }
  deleteMeal(id: number) { return this.http.delete(`${this.url}/dashboard/log/${id}/`, { withCredentials: true }); }
  getTodaySummary() { return this.http.get<any>(`${this.url}/dashboard/today/`, { withCredentials: true }); }
  getWeekSummary() { return this.http.get<any[]>(`${this.url}/dashboard/week/`, { withCredentials: true }); }
  getDailyTargets() { return this.http.get<any>(`${this.url}/dashboard/targets/`, { withCredentials: true }); }
  estimateNutrition(description: string) { return this.http.post<any>(`${this.url}/dashboard/estimate/`, { description }, { withCredentials: true }); }

  // Drinks & Recovery
  logDrink(data: any) { return this.http.post(`${this.url}/auth/drinks/`, data, { withCredentials: true }); }
  getDrinkLogs() { return this.http.get<any[]>(`${this.url}/auth/drinks/`, { withCredentials: true }); }
  getRecoveryTips() { return this.http.get<any>(`${this.url}/auth/drinks/recovery/`, { withCredentials: true }); }
}
