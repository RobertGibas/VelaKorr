from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Temat, Fiszka

@login_required
def lista_tematow(request):
    if request.method == 'POST':
        nazwa = request.POST.get('nazwa')
        opis = request.POST.get('opis', '')
        if nazwa:
            Temat.objects.create(nazwa=nazwa, opis=opis, uzytkownik=request.user)
        return redirect('lista_tematow')

    tematy = Temat.objects.filter(uzytkownik=request.user)
    context = {
        'tematy': tematy,
        'dzisiaj': timezone.now().date(),
    }
    return render(request, 'learning/lista.html', context)

@login_required
def lista_fiszek(request, temat_pk):
    temat = get_object_or_404(Temat, pk=temat_pk, uzytkownik=request.user)
    if request.method == 'POST':
        pytanie = request.POST.get('pytanie')
        odpowiedz = request.POST.get('odpowiedz')
        if pytanie and odpowiedz:
            Fiszka.objects.create(temat=temat, pytanie=pytanie, odpowiedz=odpowiedz)
        return redirect('lista_fiszek', temat_pk=temat_pk)

    fiszki = temat.fiszki.all()
    context = {
        'temat': temat,
        'fiszki': fiszki,
    }
    return render(request, 'learning/fiszki.html', context)

@login_required
def powtarzaj(request, temat_pk):
    temat = get_object_or_404(Temat, pk=temat_pk, uzytkownik=request.user)
    dzisiaj = timezone.now().date()

    sesja_klucz = f'ocenione_{temat_pk}'
    ocenione = request.session.get(sesja_klucz, [])

    fiszka = temat.fiszki.filter(
        nastepna_powtorka__lte=dzisiaj
    ).exclude(pk__in=ocenione).first()

    if not fiszka:
        fiszka = temat.fiszki.exclude(
            pk__in=ocenione
        ).order_by('nastepna_powtorka').first()

    if not fiszka:
        request.session[sesja_klucz] = []
        return render(request, 'learning/brak_fiszek.html', {'temat': temat})

    twoja_odpowiedz = None
    poprawna = None

    if request.method == 'POST':
        twoja_odpowiedz = request.POST.get('twoja_odpowiedz', '').strip()
        poprawna = twoja_odpowiedz.lower() == fiszka.odpowiedz.lower().strip()
        fiszka.zaplanuj_powtorke('znam' if poprawna else 'nie_znam')

        ocenione.append(fiszka.pk)
        request.session[sesja_klucz] = ocenione

        fiszka = Fiszka.objects.get(pk=fiszka.pk)

    context = {
        'temat': temat,
        'fiszka': fiszka,
        'twoja_odpowiedz': twoja_odpowiedz,
        'poprawna': poprawna,
        'postep': f"{len(ocenione)}/{temat.liczba_fiszek()}",
    }
    return render(request, 'learning/powtarzaj.html', context)

@login_required
def ocen_fiszke(request, fiszka_pk):
    fiszka = get_object_or_404(Fiszka, pk=fiszka_pk, temat__uzytkownik=request.user)
    wynik = request.POST.get('wynik')
    if wynik in ['znam', 'nie_znam']:
        fiszka.zaplanuj_powtorke(wynik)
    return redirect('powtarzaj', temat_pk=fiszka.temat.pk)