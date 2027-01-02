import { NgModule } from '@angular/core';
import { HTTP_INTERCEPTORS, HttpClientModule } from '@angular/common/http';
import { BrowserModule } from '@angular/platform-browser';
import { RouteReuseStrategy, RouterModule } from '@angular/router';
// Only from "lazy". The plain import registers Ionic a second time, and every style is lost.
import { IonicModule, IonicRouteStrategy } from '@ionic/angular/lazy';
import { AppComponent } from './app.component';
import { LoginPage } from './login/login.page';
import { RegisterPage } from './register/register.page';
import { signedIn } from './services/auth.guard';
import { CsrfInterceptor } from './services/csrf.interceptor';
import { SetupPage } from './setup/setup.page';
import { SharedModule } from './shared/shared.module';

@NgModule({
  declarations: [AppComponent, LoginPage, RegisterPage, SetupPage],
  imports: [
    BrowserModule,
    HttpClientModule,
    IonicModule.forRoot({ mode: 'md' }),
    SharedModule,
    RouterModule.forRoot([
      { path: 'login', component: LoginPage },
      { path: 'register', component: RegisterPage },
      { path: 'setup', component: SetupPage, canActivate: [signedIn] },
      { path: 'tabs', loadChildren: () => import('./tabs/tabs.module').then(m => m.TabsPageModule), canActivate: [signedIn] },
      { path: '**', redirectTo: 'tabs' },
    ]),
  ],
  providers: [
    { provide: RouteReuseStrategy, useClass: IonicRouteStrategy },
    { provide: HTTP_INTERCEPTORS, useClass: CsrfInterceptor, multi: true },
  ],
  bootstrap: [AppComponent],
})
export class AppModule {}
