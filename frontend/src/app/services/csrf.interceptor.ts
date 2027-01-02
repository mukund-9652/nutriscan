import { Injectable } from '@angular/core';
import { HttpBackend, HttpClient, HttpEvent, HttpHandler, HttpInterceptor, HttpRequest } from '@angular/common/http';
import { Observable, finalize, map, of, switchMap, tap } from 'rxjs';
import { environment } from '../../environments/environment';

/**
 * Sends the token that proves a change comes from the app. The token is read from the server's answer,
 * because the phone app can't read cookies that belong to the server's address.
 */
@Injectable()
export class CsrfInterceptor implements HttpInterceptor {
  private token = '';
  private http: HttpClient;

  constructor(backend: HttpBackend) { this.http = new HttpClient(backend); }

  intercept(req: HttpRequest<unknown>, next: HttpHandler): Observable<HttpEvent<unknown>> {
    if (['GET', 'HEAD', 'OPTIONS'].includes(req.method)) return next.handle(req);
    return this.getToken().pipe(
      switchMap(token => next.handle(req.clone({ setHeaders: { 'X-CSRFToken': token } }))),
      // The server changes the token when someone logs in or out
      finalize(() => { if (/\/auth\/(login|register|logout)\/$/.test(req.url)) this.token = ''; }),
    );
  }

  private getToken(): Observable<string> {
    if (this.token) return of(this.token);
    return this.http.get<{ csrfToken: string }>(environment.apiUrl + '/csrf/', { withCredentials: true }).pipe(
      map(answer => answer.csrfToken),
      tap(token => this.token = token),
    );
  }
}
