import { Component } from '@angular/core';
import { ApiService } from '../services/api.service';

@Component({
  selector: 'app-scanner',
  templateUrl: './scanner.page.html',
  styleUrls: ['./scanner.page.scss'],
  standalone: false,
})
export class ScannerPage {
  barcode = '';
  product: any = null;
  loading = false;
  error = '';

  constructor(private api: ApiService) {}

  scan() {
    if (!this.barcode) return;
    this.loading = true;
    this.error = '';
    this.product = null;
    this.api.scanProduct(this.barcode).subscribe({
      next: (data) => { this.product = data; this.loading = false; },
      error: () => { this.error = 'Product not found. Try a different barcode.'; this.loading = false; },
    });
  }

  addToPantry() {
    if (!this.product) return;
    this.api.addPantryItem({ product: this.product.id, category: 'other', quantity: 1, unit: 'item' }).subscribe({
      next: () => this.product._addedToPantry = true,
    });
  }
}
