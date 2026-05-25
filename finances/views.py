from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Wydatek, Kategoria
from .forms import WydatekForm
from django.db.models import Sum
import json

@login_required
def dashboard(request):
    if request.method == 'POST':
        form = WydatekForm(request.POST)
        if form.is_valid():
            wydatek = form.save(commit=False)
            wydatek.uzytkownik = request.user
            wydatek.save()
            return redirect('dashboard')
    else:
        form = WydatekForm()

    wydatki = Wydatek.objects.filter(uzytkownik=request.user)[:10]

    suma_wydatkow = round(Wydatek.objects.filter(
        uzytkownik=request.user, typ='wydatek'
    ).aggregate(Sum('kwota'))['kwota__sum'] or 0, 2)

    suma_przychodow = round(Wydatek.objects.filter(
        uzytkownik=request.user, typ='przychod'
    ).aggregate(Sum('kwota'))['kwota__sum'] or 0, 2)

    bilans = round(suma_przychodow - suma_wydatkow, 2)

    kategorie_dane = Wydatek.objects.filter(
        uzytkownik=request.user, typ='wydatek'
    ).values('kategoria__nazwa').annotate(
        suma=Sum('kwota')
    ).order_by('-suma')

    wykres_etykiety = [item['kategoria__nazwa'] or 'Brak kategorii' for item in kategorie_dane]
    wykres_wartosci = [float(item['suma']) for item in kategorie_dane]

    from django.utils import timezone
    from datetime import timedelta
    dzisiaj = timezone.now().date()
    dni_etykiety = []
    dni_wartosci = []

    for i in range(6, -1, -1):
        dzien = dzisiaj - timedelta(days=i)
        suma = Wydatek.objects.filter(
            uzytkownik=request.user, typ='wydatek', data=dzien
        ).aggregate(Sum('kwota'))['kwota__sum'] or 0
        dni_etykiety.append(dzien.strftime('%d.%m'))
        dni_wartosci.append(float(suma))

    context = {
        'wydatki': wydatki,
        'suma_wydatkow': suma_wydatkow,
        'suma_przychodow': suma_przychodow,
        'bilans': bilans,
        'form': form,
        'wykres_etykiety': json.dumps(wykres_etykiety),
        'wykres_wartosci': json.dumps(wykres_wartosci),
        'dni_etykiety': json.dumps(dni_etykiety),
        'dni_wartosci': json.dumps(dni_wartosci),
    }
    return render(request, 'finances/dashboard.html', context)


@login_required
def edytuj_wydatek(request, pk):
    wydatek = get_object_or_404(Wydatek, pk=pk, uzytkownik=request.user)
    if request.method == 'POST':
        form = WydatekForm(request.POST, instance=wydatek)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = WydatekForm(instance=wydatek)
    return render(request, 'finances/edytuj.html', {'form': form, 'wydatek': wydatek})
        
@login_required
def usun_wydatek(request, pk):
    wydatek = get_object_or_404(Wydatek, pk=pk, uzytkownik=request.user)
    if request.method == 'POST':
        wydatek.delete()
        return redirect('dashboard')
    return render(request, 'finances/usun.html', {'wydatek': wydatek})