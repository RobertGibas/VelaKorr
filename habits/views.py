from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Nawyk, WpisNawyku

@login_required
def lista_nawykow(request):
    nawyki = Nawyk.objects.filter(uzytkownik=request.user, aktywny=True)
    dzisiaj = timezone.now().date()

    nawyki_dane = []
    for nawyk in nawyki:
        wpis, created = WpisNawyku.objects.get_or_create(
            nawyk=nawyk,
            data=dzisiaj,
        )
        nawyki_dane.append({
            'nawyk':nawyk,
            'wpis':wpis,
            'streak':nawyk.streak(),
        })

    context = {
        'nawyki_dane': nawyki_dane,
        'dzisiaj': dzisiaj,
    }
    return render(request, 'habits/lista.html', context)

@login_required
def toggle_nawyk(request, pk):
    dzisiaj = timezone.now().date()
    wpis = get_object_or_404(WpisNawyku, nawyk__pk=pk, nawyk__uzytkownik=request.user, data=dzisiaj)
    wpis.zrobiony = not wpis.zrobiony
    wpis.save()
    return redirect('lista_nawykow')

@login_required
def dodaj_nawyk(request):
    if request.method=='POST':
        nazwa = request.POST.get('nazwa')
        ikona = request.POST.get('ikona')
        opis = request.POST.get('opis', '')
        if nazwa:
            Nawyk.objects.create(nazwa=nazwa, ikona=ikona, opis=opis, uzytkownik=request.user)
        return redirect('lista_nawykow')
    return redirect('lista_nawykow')

@login_required
def usun_nawyk(request, pk):
    nawyk = get_object_or_404(Nawyk, pk=pk, uzytkownik=request.user)
    if request.method == 'POST':
        nawyk.aktywny = False
        nawyk.save()
    return redirect('lista_nawykow')