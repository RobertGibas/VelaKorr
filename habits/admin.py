from django.contrib import admin
from .models import Nawyk, WpisNawyku

@admin.register(Nawyk)
class NawykAdmin(admin.ModelAdmin):
    list_display = ['nazwa', 'ikona', 'aktywny', 'data_utworzenia']
    list_filter = ['aktywny']

@admin.register(WpisNawyku)
class WpisNawykuAdmin(admin.ModelAdmin):
    list_display = ['nawyk', 'data', 'zrobiony']
    list_filter = ['zrobiony', 'data']