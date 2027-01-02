import { Injectable } from '@angular/core';
import { Capacitor } from '@capacitor/core';
import { LocalNotifications } from '@capacitor/local-notifications';
import { PantryItem } from '../models';

const KEY = 'remind-expiry';

/** A reminder at 9 in the morning on the day before food expires. Planned on the phone, so it works offline. */
@Injectable({ providedIn: 'root' })
export class RemindersService {
  readonly possible = Capacitor.isNativePlatform();

  get on() { return this.possible && localStorage.getItem(KEY) === 'yes'; }

  /** False when the person doesn't allow notifications */
  async turnOn(items: PantryItem[]): Promise<boolean> {
    const { display } = await LocalNotifications.requestPermissions();
    if (display !== 'granted') return false;
    localStorage.setItem(KEY, 'yes');
    await this.plan(items);
    return true;
  }

  async turnOff() {
    localStorage.removeItem(KEY);
    await this.clear();
  }

  async plan(items: PantryItem[]) {
    if (!this.on) return;
    await this.clear();
    const byDay = new Map<string, PantryItem[]>();
    for (const item of items) {
      if (item.expiry_date) byDay.set(item.expiry_date, [...(byDay.get(item.expiry_date) ?? []), item]);
    }
    const notifications = [...byDay].map(([day, food]) => {
      const at = new Date(day + 'T09:00');
      at.setDate(at.getDate() - 1);
      const names = food.slice(0, 3).map(f => f.name).join(', ') + (food.length > 3 ? ` and ${food.length - 3} more` : '');
      return { id: food[0].id, title: 'Use by tomorrow', body: names, schedule: { at, allowWhileIdle: true } };
    }).filter(n => n.schedule.at.getTime() > Date.now()).slice(0, 50);
    if (notifications.length) await LocalNotifications.schedule({ notifications });
  }

  private async clear() {
    const { notifications } = await LocalNotifications.getPending();
    if (notifications.length) await LocalNotifications.cancel({ notifications: notifications.map(n => ({ id: n.id })) });
  }
}
