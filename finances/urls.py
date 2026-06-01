from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('edytuj/<int:pk>/', views.edytuj_wydatek, name='edytuj_wydatek'),
    path('usun/<int:pk>/', views.usun_wydatek, name='usun_wydatek'),
    path('eksport/', views.eksport_csv, name='eksport_csv'),
    path('limity/', views.limity, name='limity'),
    path('limity/usun/<int:pk>/', views.usun_limit, name='usun_limit'),
    path('cele/', views.cele_oszczednosciowe, name='cele_oszczednosciowe'),
    path('cele/usun/<int:pk>/', views.usun_cel, name='usun_cel'),
    path('cele/aktualizuj/<int:pk>/', views.aktualizuj_cel, name='aktualizuj_cel'),
    path('cykliczne/', views.transakcje_cykliczne, name='transakcje_cykliczne'),
    path('cykliczne/usun/<int:pk>/', views.usun_transakcje_cykliczna, name='usun_transakcje_cykliczna'),
]