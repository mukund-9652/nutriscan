from django.urls import path
from . import views

urlpatterns = [
    path('log/', views.log_nutrition),
    path('today/', views.today_summary),
    path('week/', views.week_summary),
    path('targets/', views.daily_targets),
]
