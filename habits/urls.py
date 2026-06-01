from django.urls import path
from . import views

urlpatterns = [
    path('nawyki/', views.lista_nawykow, name='lista_nawykow'),
    path('nawyki/toggle/<int:pk>/', views.toggle_nawyk, name='toggle_nawyk'),
    path('nawyki/produktywnosc/<int:pk>/', views.zapisz_produktywnosc, name='zapisz_produktywnosc'),
    path('nawyki/dodaj/', views.dodaj_nawyk, name='dodaj_nawyk'),
    path('nawyki/usun/<int:pk>/', views.usun_nawyk, name='usun_nawyk'),
]