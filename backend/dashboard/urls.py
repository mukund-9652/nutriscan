from django.urls import path
from . import views

urlpatterns = [
    path('log/', views.log_nutrition),
    path('log/<int:pk>/', views.meal_detail),
    path('today/', views.today_summary),
    path('week/', views.week_summary),
    path('targets/', views.daily_targets),
    path('recent/', views.recent_foods),
    path('estimate/', views.estimate_nutrition),
]
