from django.contrib import admin
from .models import Temat, Fiszka

@admin.register(Temat)
class TematAdmin(admin.ModelAdmin):
    list_display = ['nazwa', 'liczba_fiszek', 'data_utworzenia']

@admin.register(Fiszka)
class FiszkaAdmin(admin.ModelAdmin):
    list_display = ['temat', 'pytanie', 'poziom', 'nastepna_powtorka', 'liczba_powtorzen']
    list_filter = ['temat', 'poziom']