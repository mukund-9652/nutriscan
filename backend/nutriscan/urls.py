from django.contrib import admin
from django.urls import path, include
from django.middleware.csrf import get_token
from django.http import JsonResponse


def csrf_token_view(request):
    return JsonResponse({'csrfToken': get_token(request)})


urlpatterns = [
    path('api/csrf/', csrf_token_view),
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path('api/products/', include('products.urls')),
    path('api/pantry/', include('pantry.urls')),
    path('api/planner/', include('planner.urls')),
    path('api/dashboard/', include('dashboard.urls')),
]
