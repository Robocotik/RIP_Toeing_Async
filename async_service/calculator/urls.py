from django.urls import path
from . import views

urlpatterns = [
    path('calculate/', views.calculate_services, name='calculate_services'),
    path('health/', views.health_check, name='health_check'),
]
