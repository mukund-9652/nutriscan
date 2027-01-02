from django.urls import path
from . import views

urlpatterns = [
    path('generate/', views.generate_plan),
    path('suggest/', views.suggest),
    path('plans/', views.list_plans),
    path('plans/<int:pk>/', views.plan_detail),
    path('plans/<int:pk>/swap/', views.swap),
    path('plans/<int:pk>/grocery-list/', views.grocery_list),
    path('grocery/<int:pk>/toggle/', views.toggle_grocery),
]
