from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('edytuj/<int:pk>/', views.edytuj_wydatek, name='edytuj_wydatek'),
    path('usun/<int:pk>/', views.usun_wydatek, name='usun_wydatek'),
]