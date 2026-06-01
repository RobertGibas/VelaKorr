from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta
from django.http import HttpResponse
import json
import csv
from datetime import timedelta
from .models import Wydatek, Kategoria, LimitKategorii, CelOszczednosciowy, TransakcjaCykliczna
from .forms import WydatekForm, LimitKategoriiForm, CelOszczednosciowyForm, TransakcjaCyklicznaForm, FiltrTransakcjiForm

def dodaj_transakcje_cykliczne(user):
    dzisiaj = timezone.now().date()
    transakcje = TransakcjaCykliczna.objects.filter(uzytkownik=user, aktywna=True)
    for t in transakcje:
        powinno_dodac = False
        if t.ostatnie_dodanie is None:
            powinno_dodac = True
        elif t.czestotliwosc == 'miesieczna':
            if dzisiaj.month != t.ostatnie_dodanie.month or dzisiaj.year != t.ostatnie_dodanie.year:
                if dzisiaj.day >= t.dzien_miesiaca:
                    powinno_dodac = True
        elif t.czestotliwosc == 'tygodniowa':
            if (dzisiaj - t.ostatnie_dodanie).days >= 7:
                powinno_dodac = True
        elif t.czestotliwosc == 'roczna':
            if dzisiaj.year != t.ostatnie_dodanie.year:
                powinno_dodac = True
        
        if powinno_dodac:
            Wydatek.objects.create(
                uzytkownik=user,
                tytul=t.tytul,
                kwota=t.kwota,
                typ=t.typ,
                kategoria=t.kategoria,
                jest_cykliczny=True
            )
            t.ostatnie_dodanie = dzisiaj
            t.save()

@login_required
def dashboard(request):
    dodaj_transakcje_cykliczne(request.user)

    dzisiaj = timezone.now().date()

    if request.method == 'POST':
        form = WydatekForm(request.POST)
        if form.is_valid():
            wydatek = form.save(commit=False)
            wydatek.uzytkownik = request.user
            wydatek.save()
            return redirect('dashboard')
    else:
        form = WydatekForm()

    form.fields['kategoria'].queryset = Kategoria.objects.all()

    filtr_form = FiltrTransakcjiForm(request.user, request.GET)
    wydatki = Wydatek.objects.filter(uzytkownik=request.user)

    if filtr_form.is_valid():
        if filtr_form.cleaned_data.get('szukaj'):
            wydatki = wydatki.filter(tytul__icontains=filtr_form.cleaned_data['szukaj'])
        if filtr_form.cleaned_data.get('typ'):
            wydatki = wydatki.filter(typ=filtr_form.cleaned_data['typ'])
        if filtr_form.cleaned_data.get('kategoria'):
            wydatki = wydatki.filter(kategoria=filtr_form.cleaned_data['kategoria'])
        if filtr_form.cleaned_data.get('data_od'):
            wydatki = wydatki.filter(data__gte=filtr_form.cleaned_data['data_od'])
        if filtr_form.cleaned_data.get('data_do'):
            wydatki = wydatki.filter(data__lte=filtr_form.cleaned_data['data_do'])

    wydatki = wydatki[:20]

    suma_wydatkow = round(Wydatek.objects.filter(
        uzytkownik=request.user, typ='wydatek'
    ).aggregate(Sum('kwota'))['kwota__sum'] or 0, 2)

    suma_przychodow = round(Wydatek.objects.filter(
        uzytkownik=request.user, typ='przychod'
    ).aggregate(Sum('kwota'))['kwota__sum'] or 0, 2)

    bilans = round(suma_przychodow - suma_wydatkow, 2)

    wydatki_miesiac = round(Wydatek.objects.filter(
        uzytkownik=request.user,
        typ='wydatek',
        data__month=dzisiaj.month,
        data__year=dzisiaj.year,
    ).aggregate(Sum('kwota'))['kwota__sum'] or 0, 2)

    dni_w_miesiacu = 30
    budzet_dzienny = round((suma_przychodow - wydatki_miesiac) / dni_w_miesiacu, 2) if suma_przychodow > 0 else 0

    kategorie_dane = Wydatek.objects.filter(
        uzytkownik=request.user, typ='wydatek'
    ).values('kategoria__nazwa').annotate(
        suma=Sum('kwota')
    ).order_by('-suma')

    wykres_etykiety = [item['kategoria__nazwa'] or 'Brak' for item in kategorie_dane]
    wykres_wartosci = [float(item['suma']) for item in kategorie_dane]

    dni_etykiety = []
    dni_wartosci = []
    for i in range(6,-1,-1):
        dzien = dzisiaj - timedelta(days=i)
        suma = Wydatek.objects.filter(
            uzytkownik=request.user, typ='wydatek', data=dzien
        ).aggregate(Sum('kwota'))['kwota__sum'] or 0
        dni_etykiety.append(dzien.strftime('%d.%m'))
        dni_wartosci.append(float(suma))

    miesiace_etykiety = []
    miesiace_wydatki = []
    miesiace_przychody = []
    for i in range(5,-1,-1):
        miesiac = dzisiaj.month - i
        rok = dzisiaj.year
        if miesiac <= 0:
            miesiac +=12
            rok -= 1
        w = Wydatek.objects.filter(
            uzytkownik=request.user, typ='wydatek',
            data__month=miesiac, data__year=rok
        ).aggregate(Sum('kwota'))['kwota__sum'] or 0
        p = Wydatek.objects.filter(
            uzytkownik=request.user, typ='przychod',
            data__month=miesiac, data__year=rok
        ).aggregate(Sum('kwota'))['kwota__sum'] or 0
        miesiace_etykiety.append(f"{miesiac:02d}/{rok}")
        miesiace_wydatki.append(float(w))
        miesiace_przychody.append(float(p))

    limity = LimitKategorii.objects.filter(
       uzytkownik=request.user,
        miesiac=dzisiaj.month,
        rok=dzisiaj.year,
    )

    cele = CelOszczednosciowy.objects.filter(uzytkownik=request.user, aktywny=True)
    transakcje_cykliczne = TransakcjaCykliczna.objects.filter(uzytkownik=request.user, aktywna=True)

    context = {
        'form': form,
        'filtr_form': filtr_form,
        'limit_form': LimitKategoriiForm(user=request.user),
        'cel_form': CelOszczednosciowyForm(),
        'cykliczna_form': TransakcjaCyklicznaForm(),
        'wydatki': wydatki,
        'suma_wydatkow': suma_wydatkow,
        'suma_przychodow': suma_przychodow,
        'bilans': bilans,
        'wydatki_miesiac': wydatki_miesiac,
        'budzet_dzienny': budzet_dzienny,
        'wykres_etykiety': json.dumps(wykres_etykiety),
        'wykres_wartosci': json.dumps(wykres_wartosci),
        'dni_etykiety': json.dumps(dni_etykiety),
        'dni_wartosci': json.dumps(dni_wartosci),
        'miesiace_etykiety': json.dumps(miesiace_etykiety),
        'miesiace_wydatki': json.dumps(miesiace_wydatki),
        'miesiace_przychody': json.dumps(miesiace_przychody),
        'limity': limity,
        'cele': cele,
        'transakcje_cykliczne': transakcje_cykliczne,
        'dzisiaj': dzisiaj,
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

@login_required
def eksport_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="transakcje.csv"'
    writer = csv.writer(response)
    writer.writerow(['Tytul', 'Kwota', 'Typ', 'Kategoria', 'Data', 'Notatka'])
    wydatki = Wydatek.objects.filter(uzytkownik=request.user)
    for w in wydatki:
        writer.writerow([
            w.tytul,
            w.kwota,
            w.typ,
            w.kategoria.nazwa if w.kategoria else '',
            w.data,
            w.notatka,
        ])
    return response

@login_required
def limity(request):
    if request.method == 'POST':
        form = LimitKategoriiForm(user=request.user, data=request.POST)
        if form.is_valid():
            limit = form.save(commit=False)
            limit.uzytkownik = request.user
            limit.miesiac = timezone.now().date().month
            limit.rok = timezone.now().date().year
            limit.save()
        else:
            print("BLEDY LIMITU:", form.errors)
    return redirect('dashboard')

@login_required
def usun_limit(request, pk):
    limit = get_object_or_404(LimitKategorii, pk=pk, uzytkownik=request.user)
    if request.method == 'POST':
        limit.delete()
    return redirect('dashboard')

@login_required
def cele_oszczednosciowe(request):
    if request.method == 'POST':
        form = CelOszczednosciowyForm(request.POST)
        if form.is_valid():
            cel = form.save(commit=False)
            cel.uzytkownik = request.user
            cel.save()
        else:
            request.session['cel_form_errors'] = form.errors.as_json()
    return redirect('dashboard')

@login_required
def usun_cel(request, pk):
    cel = get_object_or_404(CelOszczednosciowy, pk=pk, uzytkownik=request.user)
    if request.method == 'POST':
        cel.delete()
    return redirect('dashboard')

@login_required
def aktualizuj_cel(request, pk):
    cel = get_object_or_404(CelOszczednosciowy, pk=pk, uzytkownik=request.user)
    if request.method == 'POST':
        kwota = request.POST.get('kwota_aktualna')
        if kwota:
            cel.kwota_aktualna = kwota
            cel.save()
    return redirect('dashboard')

@login_required
def transakcje_cykliczne(request):
    if request.method == 'POST':
        form = TransakcjaCyklicznaForm(request.POST)
        if form.is_valid():
            t = form.save(commit=False)
            t.uzytkownik = request.user
            t.save()
            return redirect('dashboard')
    return redirect('dashboard')

@login_required
def usun_transakcje_cykliczna(request, pk):
    t = get_object_or_404(TransakcjaCykliczna, pk=pk, uzytkownik=request.user)
    if request.method == 'POST':
        Wydatek.objects.filter(
            uzytkownik=request.user,
            tytul=t.tytul,
            jest_cykliczny=True,
        ).delete()
        t.delete()
    return redirect('dashboard')