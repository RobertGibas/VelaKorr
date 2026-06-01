from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Nawyk, WpisNawyku, KategoriaNawyku
import json


@login_required
def lista_nawykow(request):
    nawyki = Nawyk.objects.filter(uzytkownik=request.user, aktywny=True)
    dzisiaj = timezone.now().date()
    nawyki_dane = []
    for nawyk in nawyki:
        wpis, created = WpisNawyku.objects.get_or_create(nawyk=nawyk, data=dzisiaj)
        nawyk.aktualizuj_najlepszy_streak()
        nawyki_dane.append({
            'nawyk': nawyk,
            'wpis': wpis,
            'streak': nawyk.streak(),
            'ostatnie_7': nawyk.ostatnie_7_dni(),
        })
    wykres_dane = []
    etykiety = []
    for nawyk in nawyki:
        punkty = []
        etykiety = []
        for i in range(29, -1, -1):
            dzien = dzisiaj - timezone.timedelta(days=i)
            wpis = nawyk.wpisy.filter(data=dzien).first()
            punkty.append(wpis.procent_produktywnosci if wpis and wpis.procent_produktywnosci is not None else None)
            etykiety.append(dzien.strftime('%d.%m'))
        wykres_dane.append({'nazwa': nawyk.nazwa, 'dane': punkty})
    context = {
        'nawyki_dane': nawyki_dane,
        'dzisiaj': dzisiaj,
        'etykiety': json.dumps(etykiety if nawyki else []),
        'wykres_dane': json.dumps(wykres_dane),
        'kategorie': KategoriaNawyku.objects.all(),
    }
    return render(request, 'habits/lista.html', context)


@login_required
def toggle_nawyk(request, pk):
    dzisiaj = timezone.now().date()
    wpis = get_object_or_404(WpisNawyku, nawyk__pk=pk, nawyk__uzytkownik=request.user, data=dzisiaj)
    wpis.zrobiony = not wpis.zrobiony
    wpis.save()
    nawyk = wpis.nawyk
    nawyk.aktualizuj_najlepszy_streak()
    return redirect('lista_nawykow')


@login_required
def zapisz_produktywnosc(request, pk):
    if request.method == 'POST':
        dzisiaj = timezone.now().date()
        nawyk = get_object_or_404(Nawyk, pk=pk, uzytkownik=request.user)
        wpis, created = WpisNawyku.objects.get_or_create(nawyk=nawyk, data=dzisiaj)
        procent = request.POST.get('procent')
        notatka = request.POST.get('notatka', '')
        if procent is not None:
            wpis.procent_produktywnosci = int(procent)
        wpis.notatka = notatka
        wpis.save()
    return redirect('lista_nawykow')


@login_required
def dodaj_nawyk(request):
    if request.method == 'POST':
        nazwa = request.POST.get('nazwa')
        ikona = request.POST.get('ikona')
        opis = request.POST.get('opis', '')
        kategoria_pk = request.POST.get('kategoria')
        if nazwa:
            nawyk = Nawyk.objects.create(nazwa=nazwa, ikona=ikona, opis=opis, uzytkownik=request.user)
            if kategoria_pk:
                try:
                    nawyk.kategoria = KategoriaNawyku.objects.get(pk=kategoria_pk)
                    nawyk.save()
                except KategoriaNawyku.DoesNotExist:
                    pass
    return redirect('lista_nawykow')


@login_required
def usun_nawyk(request, pk):
    nawyk = get_object_or_404(Nawyk, pk=pk, uzytkownik=request.user)
    if request.method == 'POST':
        nawyk.aktywny = False
        nawyk.save()
    return redirect('lista_nawykow')
