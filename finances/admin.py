from django.contrib import admin
from .models import Kategoria, Wydatek, LimitKategorii, CelOszczednosciowy, TransakcjaCykliczna

@admin.register(Kategoria)
class KategoriaAdmin(admin.ModelAdmin):
    list_display = ['nazwa', 'ikona']

@admin.register(Wydatek)
class WydatekAdmin(admin.ModelAdmin):
    list_display = ['tytul', 'kwota', 'typ', 'kategoria', 'data']
    list_filter = ['typ', 'kategoria']
    search_fields = ['tytul']

@admin.register(LimitKategorii)
class LimitKategoriiAdmin(admin.ModelAdmin):
    list_display = ['kategoria', 'limit_kwota', 'miesiac', 'rok', 'uzytkownik']
    list_filter = ['rok', 'miesiac']

@admin.register(CelOszczednosciowy)
class CelOszczednosiowyAdmin(admin.ModelAdmin):
    list_display = ['nazwa', 'kwota_cel', 'kwota_aktualna', 'data_docelowa', 'aktywny']
    list_filter = ['aktywny']

@admin.register(TransakcjaCykliczna)
class TransakcjaCyklicznaAdmin(admin.ModelAdmin):
    list_display = ['tytul', 'kwota', 'typ', 'czestotliwosc', 'dzien_miesiaca', 'aktywna']
    list_filter = ['aktywna', 'czestotliwosc']