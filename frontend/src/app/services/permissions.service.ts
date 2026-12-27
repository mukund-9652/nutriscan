import { Injectable } from '@angular/core';
import { AlertController } from '@ionic/angular/lazy';

@Injectable({ providedIn: 'root' })
export class PermissionsService {
  constructor(private alertCtrl: AlertController) {}

  async requestNotifications(): Promise<boolean> {
    if (!('Notification' in window)) return false;
    if (Notification.permission === 'granted') return true;
    if (Notification.permission === 'denied') return false;

    const alert = await this.alertCtrl.create({
      header: 'Stay on Track',
      message: 'Allow notifications to get meal reminders, recovery tips, and pantry expiry alerts.',
      buttons: [
        { text: 'Not Now', role: 'cancel' },
        { text: 'Allow', handler: () => {} }
      ]
    });
    await alert.present();
    const { role } = await alert.onDidDismiss();
    if (role === 'cancel') return false;

    const result = await Notification.requestPermission();
    return result === 'granted';
  }

  async requestCamera(): Promise<boolean> {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
      stream.getTracks().forEach(t => t.stop());
      return true;
    } catch {
      const alert = await this.alertCtrl.create({
        header: 'Camera Access Needed',
        message: 'NutriScan needs camera access to scan barcodes. Please enable it in your browser or device settings.',
        buttons: ['OK']
      });
      await alert.present();
      return false;
    }
  }

  async pickImageFromGallery(): Promise<File | null> {
    return new Promise((resolve) => {
      const input = document.createElement('input');
      input.type = 'file';
      input.accept = 'image/*';
      input.onchange = () => {
        resolve(input.files?.[0] || null);
      };
      input.click();
    });
  }
}
