import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { catchError, finalize, map, of } from 'rxjs';
import { ApiService } from './api.service';
import { UiService } from './ui.service';

export const signedIn: CanActivateFn = () => {
  const router = inject(Router);
  const ui = inject(UiService);
  const slow = setTimeout(() => ui.waking.set(true), 2500);
  return inject(ApiService).me().pipe(
    map(() => true),
    catchError(error => of(router.createUrlTree(['/login'], [401, 403].includes(error.status) ? {} : { queryParams: { offline: 1 } }))),
    finalize(() => { clearTimeout(slow); ui.waking.set(false); }),
  );
};
