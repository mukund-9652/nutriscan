from django.urls import path
from . import views

urlpatterns = [
    path('', views.PantryListCreate.as_view()),
    path('<int:pk>/', views.PantryDetail.as_view()),
    path('expiring/', views.expiring_items),
    path('categories/', views.pantry_categories),
]
