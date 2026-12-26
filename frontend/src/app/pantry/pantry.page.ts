import { Component, OnInit } from '@angular/core';
import { AlertController } from '@ionic/angular';
import { ApiService } from '../services/api.service';

@Component({
  selector: 'app-pantry',
  templateUrl: './pantry.page.html',
  styleUrls: ['./pantry.page.scss'],
  standalone: false,
})
export class PantryPage implements OnInit {
  items: any[] = [];
  expiring: any[] = [];
  categories: any[] = [];

  constructor(private api: ApiService, private alertCtrl: AlertController) {}

  ngOnInit() { this.load(); }

  ionViewWillEnter() { this.load(); }

  load() {
    this.api.getPantry().subscribe(items => this.items = items);
    this.api.getExpiringItems().subscribe(items => this.expiring = items);
    this.api.getCategories().subscribe(cats => this.categories = cats);
  }

  async addItem() {
    const alert = await this.alertCtrl.create({
      header: 'Add Pantry Item',
      inputs: [
        { name: 'custom_name', placeholder: 'Item name', type: 'text' },
        { name: 'quantity', placeholder: 'Quantity', type: 'number', min: 1 },
        { name: 'unit', placeholder: 'Unit (kg, pcs, etc)', type: 'text' },
      ],
      buttons: [
        { text: 'Cancel', role: 'cancel' },
        {
          text: 'Add',
          handler: (data) => {
            this.api.addPantryItem({
              custom_name: data.custom_name,
              quantity: data.quantity || 1,
              unit: data.unit || 'item',
              category: 'other',
            }).subscribe(() => this.load());
          },
        },
      ],
    });
    await alert.present();
  }

  deleteItem(id: number) {
    this.api.deletePantryItem(id).subscribe(() => this.load());
  }
}
