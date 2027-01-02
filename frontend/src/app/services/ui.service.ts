import { Injectable, Type, signal } from '@angular/core';
import { HttpErrorResponse } from '@angular/common/http';
import { AlertController, ModalController, ToastController } from '@ionic/angular/lazy';
import { Subject } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class UiService {
  /** Something eaten or drunk was added, changed or deleted */
  readonly foodChanged = new Subject<void>();

  /** The server is taking long to answer the first request */
  readonly waking = signal(false);

  constructor(private toasts: ToastController, private alerts: AlertController, private modals: ModalController) {}

  async say(message: string, undo?: () => void) {
    const buttons = undo ? [{ text: 'Undo', handler: undo }] : [];
    const toast = await this.toasts.create({
      message, buttons, duration: undo ? 5000 : 2000, position: 'bottom', positionAnchor: 'tabs',
    });
    await toast.present();
  }

  fail(error: unknown) { this.say(this.errorText(error)); }

  errorText(error: unknown): string {
    if (error instanceof HttpErrorResponse) {
      if (error.status === 0) return "Can't reach NutriScan. Check your connection and try again.";
      if (error.error?.error) return error.error.error;
      const first = error.status === 400 && Object.values(error.error ?? {})[0];
      if (Array.isArray(first)) return String(first[0]);
    }
    return 'That didn\'t work. Please try again.';
  }

  async confirm(header: string, message: string, yes: string): Promise<boolean> {
    const alert = await this.alerts.create({
      header, message, buttons: [{ text: 'Cancel', role: 'cancel' }, { text: yes, role: 'yes' }],
    });
    await alert.present();
    return (await alert.onDidDismiss()).role === 'yes';
  }

  async openSheet(component: Type<unknown>, componentProps: object = {}) {
    const modal = await this.modals.create({
      component, componentProps, cssClass: 'sheet', initialBreakpoint: 1, breakpoints: [0, 1],
    });
    await modal.present();
    return modal.onDidDismiss();
  }

  closeSheet(data?: unknown) { return this.modals.dismiss(data); }
}
