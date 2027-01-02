import { Component, OnDestroy, signal } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { Capacitor } from '@capacitor/core';
import { BarcodeFormat, BarcodeScanner } from '@capacitor-mlkit/barcode-scanning';
import { Html5Qrcode } from 'html5-qrcode';
import { mealForNow } from '../dates';
import { Food, Product } from '../models';
import { ApiService } from '../services/api.service';
import { UiService } from '../services/ui.service';
import { FoodSheetComponent } from '../shared/food-sheet.component';
import { PantrySheetComponent } from '../shared/pantry-sheet.component';
import { pickPhoto } from '../shared/photo';

const VERDICTS = {
  avoid: { title: 'Not for you', icon: 'close-circle' },
  unknown: { title: "Can't tell. Read the pack", icon: 'help-circle' },
  caution: { title: 'Fine now and then', icon: 'alert-circle' },
  ok: { title: 'Fits you well', icon: 'checkmark-circle' },
};

@Component({ selector: 'app-scanner', templateUrl: './scanner.page.html', styleUrls: ['./scanner.page.scss'], standalone: false })
export class ScannerPage implements OnDestroy {
  readonly verdicts = VERDICTS;
  readonly product = signal<Product | null>(null);
  readonly loading = signal(false);
  readonly camera = signal(false);
  readonly error = signal('');
  readonly notFound = signal(false);
  barcode = '';
  grams = 100;
  private reader: Html5Qrcode | null = null;
  private opened: string | null = null;

  constructor(private api: ApiService, private ui: UiService, private route: ActivatedRoute) {}

  ionViewDidEnter() {
    // Each tap on "Barcode" has its own number, so coming back to this tab doesn't open the camera again
    const at = this.route.snapshot.queryParamMap.get('at');
    if (at && at !== this.opened) { this.opened = at; this.start(); }
  }
  ionViewWillLeave() { this.stop(); }
  ngOnDestroy() { this.stop(); }

  async start() {
    this.product.set(null);
    this.error.set('');
    this.notFound.set(false);
    if (Capacitor.isNativePlatform() && await this.scanWithPhone()) return;
    this.camera.set(true);
    setTimeout(async () => {
      try {
        this.reader = new Html5Qrcode('reader');
        await this.reader.start({ facingMode: 'environment' }, { fps: 10, qrbox: { width: 270, height: 140 } },
          code => { this.stop(); this.lookUp(code); }, () => {});
      } catch {
        this.reader = null;
        this.camera.set(false);
        this.error.set("The camera can't be used. Allow it in your settings, or type the number under the barcode.");
      }
    }, 50);
  }

  /** Google's own scanner, which needs no camera permission. False if this phone doesn't have it. */
  private async scanWithPhone(): Promise<boolean> {
    try {
      const { available } = await BarcodeScanner.isGoogleBarcodeScannerModuleAvailable();
      if (!available) { BarcodeScanner.installGoogleBarcodeScannerModule().catch(() => {}); return false; }
      const { barcodes } = await BarcodeScanner.scan({
        formats: [BarcodeFormat.Ean13, BarcodeFormat.Ean8, BarcodeFormat.UpcA, BarcodeFormat.UpcE],
      });
      if (barcodes[0]?.rawValue) this.lookUp(barcodes[0].rawValue);
      return true;
    } catch (e) {
      return /cancel/i.test(String((e as Error)?.message));
    }
  }

  async stop() {
    const reader = this.reader;
    this.reader = null;
    this.camera.set(false);
    try { await reader?.stop(); } catch { /* it was already stopped */ }
  }

  async fromPhoto() {
    const file = await pickPhoto(false);
    if (!file) return;
    try {
      this.lookUp(await new Html5Qrcode('photo-reader').scanFile(file, false));
    } catch {
      this.error.set('No barcode found in that picture. Try a sharper one.');
    }
  }

  lookUp(code = this.barcode) {
    this.barcode = code.trim();
    if (!this.barcode) return;
    this.product.set(null);
    this.error.set('');
    this.notFound.set(false);
    this.loading.set(true);
    this.api.scanProduct(this.barcode).subscribe({
      next: product => {
        this.grams = product.serving_grams || 100;
        this.product.set(product);
        this.loading.set(false);
      },
      error: e => {
        this.loading.set(false);
        if (e.status === 404) this.notFound.set(true); else this.error.set(this.ui.errorText(e));
      },
    });
  }

  changeGrams(by: number) { this.grams = Math.min(2000, Math.max(5, Math.round(((+this.grams || 0) + by) / 5) * 5)); }

  calories(product: Product) { return Math.round(product.calories * (+this.grams || 0) / 100); }

  eat(product: Product) {
    const part = (+this.grams || 0) / 100;
    const food: Food = {
      name: product.name, amount: `${this.grams} g`,
      calories: product.calories * part, protein: product.protein * part, carbs: product.carbs * part,
      fat: product.fat * part, fiber: product.fiber * part,
      warnings: product.verdict.verdict === 'avoid' ? product.verdict.warnings.slice(0, 2) : [],
    };
    this.ui.openSheet(FoodSheetComponent, { foods: [food], mealType: mealForNow() });
  }

  keep(product: Product) {
    this.ui.openSheet(PantrySheetComponent, { item: { product: product.id, name: product.name, unit: 'pack', quantity: 1 } });
  }

  describeInstead() { this.ui.openSheet(FoodSheetComponent); }
}
