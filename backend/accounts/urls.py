from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_view),
    path('login/', views.login_view),
    path('logout/', views.logout_view),
    path('me/', views.me_view),
    path('profile/', views.profile_view),
    path('profile/allergies/', views.AllergyListCreate.as_view()),
    path('profile/allergies/<int:pk>/', views.AllergyDelete.as_view()),
    path('profile/restrictions/', views.RestrictionListCreate.as_view()),
    path('profile/restrictions/<int:pk>/', views.RestrictionDelete.as_view()),
    path('drinks/', views.drink_log_view),
    path('drinks/recovery/', views.recovery_tips),
]
