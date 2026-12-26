from django.urls import path
from . import views

urlpatterns = [
    path('scan/<str:barcode>/', views.scan_product),
    path('search/', views.search_products),
]
