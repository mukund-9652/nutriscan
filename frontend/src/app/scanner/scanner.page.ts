import { Component, OnDestroy, ChangeDetectorRef } from '@angular/core';
import { ApiService } from '../services/api.service';
import { PermissionsService } from '../services/permissions.service';
import { Html5Qrcode } from 'html5-qrcode';

@Component({
  selector: 'app-scanner',
  templateUrl: './scanner.page.html',
  styleUrls: ['./scanner.page.scss'],
  standalone: false,
})
export class ScannerPage implements OnDestroy {
  barcode = '';
  product: any = null;
  loading = false;
  error = '';
  showCamera = false;
  private html5Qrcode: Html5Qrcode | null = null;

  constructor(private api: ApiService, private permissions: PermissionsService, private cdr: ChangeDetectorRef) {}

  async startCamera() {
    const granted = await this.permissions.requestCamera();
    if (!granted) return;

    this.showCamera = true;
    this.error = '';
    this.cdr.detectChanges();

    setTimeout(async () => {
      try {
        this.html5Qrcode = new Html5Qrcode('barcode-reader');
        await this.html5Qrcode.start(
          { facingMode: 'environment' },
          { fps: 10, qrbox: { width: 280, height: 150 } },
          (decodedText) => {
            this.barcode = decodedText;
            this.stopCamera();
            this.scan();
          },
          () => {}
        );
      } catch {
        this.error = 'Camera access denied. Please allow camera permissions or enter barcode manually.';
        this.showCamera = false;
        this.cdr.detectChanges();
      }
    }, 100);
  }

  async stopCamera() {
    if (this.html5Qrcode) {
      try { await this.html5Qrcode.stop(); } catch {}
      this.html5Qrcode = null;
    }
    this.showCamera = false;
    this.cdr.markForCheck();
  }

  scan() {
    if (!this.barcode) return;
    this.loading = true;
    this.error = '';
    this.product = null;
    this.cdr.detectChanges();
    this.api.scanProduct(this.barcode).subscribe({
      next: (data) => { this.product = data; this.loading = false; this.cdr.detectChanges(); },
      error: () => { this.error = 'Product not found. Try a different barcode.'; this.loading = false; this.cdr.detectChanges(); },
    });
  }

  async scanFromGallery() {
    const file = await this.permissions.pickImageFromGallery();
    if (!file) return;
    this.error = '';
    try {
      const scanner = new Html5Qrcode('barcode-reader-hidden');
      const result = await scanner.scanFile(file, true);
      this.barcode = result;
      scanner.clear();
      this.scan();
    } catch {
      this.error = 'No barcode found in the image. Try a clearer photo.';
      this.cdr.detectChanges();
    }
  }

  addToPantry() {
    if (!this.product) return;
    this.api.addPantryItem({ product: this.product.id, category: 'other', quantity: 1, unit: 'item' }).subscribe({
      next: () => { this.product._addedToPantry = true; this.cdr.detectChanges(); },
    });
  }

  ngOnDestroy() {
    this.stopCamera();
  }
}
