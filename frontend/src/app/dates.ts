import { MealType } from './models';

/** The date on this phone as 2027-01-31. toISOString() would give the date in London. */
export function isoDay(date = new Date()): string {
  return [date.getFullYear(), date.getMonth() + 1, date.getDate()].map(n => String(n).padStart(2, '0')).join('-');
}

export function inDays(days: number): string {
  const date = new Date();
  date.setDate(date.getDate() + days);
  return isoDay(date);
}

export function daysUntil(day: string): number {
  return Math.round((new Date(day + 'T12:00').getTime() - new Date(isoDay() + 'T12:00').getTime()) / 86_400_000);
}

export function expiryText(day: string): string {
  const days = daysUntil(day);
  if (days < -1) return `Expired ${-days} days ago`;
  if (days === -1) return 'Expired yesterday';
  if (days === 0) return 'Use today';
  if (days === 1) return 'Use by tomorrow';
  if (days < 7) return `Use within ${days} days`;
  return 'Good until ' + new Date(day + 'T12:00').toLocaleDateString(undefined, { day: 'numeric', month: 'short' });
}

export function mealForNow(hour = new Date().getHours()): MealType {
  if (hour >= 4 && hour < 11) return 'breakfast';
  if (hour >= 11 && hour < 16) return 'lunch';
  if (hour >= 18 && hour < 23) return 'dinner';
  return 'snack';
}
