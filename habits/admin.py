from django.contrib import admin
from .models import KategoriaNawyku, Nawyk, WpisNawyku

@admin.register(KategoriaNawyku)
class KategoriaNawykuAdmin(admin.ModelAdmin):
    list_display = ['nazwa', 'kolor']

@admin.register(Nawyk)
class NawykAdmin(admin.ModelAdmin):
    list_display = ['nazwa', 'ikona', 'kategoria', 'aktywny', 'najlepszy_streak']
    list_filter = ['aktywny', 'kategoria']

@admin.register(WpisNawyku)
class WpisNawykulAdmin(admin.ModelAdmin):
    list_display = ['nawyk', 'data', 'zrobiony', 'procent_produktywnosci']
    list_filter = ['zrobiony', 'data']