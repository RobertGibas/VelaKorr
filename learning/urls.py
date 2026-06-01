from django.urls import path
from . import views

urlpatterns = [
    path('nauka/', views.lista_tematow, name='lista_tematow'),
    path('nauka/<int:temat_pk>/', views.lista_fiszek, name='lista_fiszek'),
    path('nauka/<int:temat_pk>/powtarzaj/', views.powtarzaj, name='powtarzaj'),
    path('nauka/fiszka/<int:fiszka_pk>/ocen/', views.ocen_fiszke, name='ocen_fiszke'),
    path('nauka/<int:temat_pk>/statystyki/', views.statystyki_tematu, name='statystyki_tematu'),
]