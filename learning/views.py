from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Sum, Count, Avg
from .models import Temat, Fiszka, SesjaPowtorki

@login_required
def lista_tematow(request):
    if request.method == 'POST':
        nazwa = request.POST.get('nazwa')
        opis = request.POST.get('opis', '')
        if nazwa:
            Temat.objects.create(nazwa=nazwa, opis=opis, uzytkownik=request.user)
        return redirect('lista_tematow')

    tematy = Temat.objects.filter(uzytkownik=request.user)
    total_do_powtorzenia = sum(t.fiszki_do_powtorzenia() for t in tematy)

    context = {
        'tematy': tematy,
        'dzisiaj': timezone.now().date(),
        'total_do_powtorzenia': total_do_powtorzenia,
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
    context = {'temat': temat, 'fiszki': fiszki}
    return render(request, 'learning/fiszki.html', context)


@login_required
def powtarzaj(request, temat_pk):
    temat = get_object_or_404(Temat, pk=temat_pk, uzytkownik=request.user)
    dzisiaj = timezone.now().date()

    sesja_klucz   = f'ocenione_{temat_pk}'
    sesja_id_klucz = f'sesja_id_{temat_pk}'
    ocenione = request.session.get(sesja_klucz, [])

    # pobierz lub utwórz SesjaPowtorki
    sesja_id = request.session.get(sesja_id_klucz)
    sesja_db = None
    if sesja_id:
        sesja_db = SesjaPowtorki.objects.filter(pk=sesja_id).first()

    if not sesja_db:
        sesja_db = SesjaPowtorki.objects.create(
            uzytkownik=request.user,
            temat=temat,
        )
        request.session[sesja_id_klucz] = sesja_db.pk

    # wybierz fiszkę
    fiszka = temat.fiszki.filter(
        nastepna_powtorka__lte=dzisiaj
    ).exclude(pk__in=ocenione).first()

    if not fiszka:
        fiszka = temat.fiszki.exclude(
            pk__in=ocenione
        ).order_by('nastepna_powtorka').first()

    # koniec sesji
    if not fiszka:
        if sesja_db and not sesja_db.czas_koniec:
            sesja_db.czas_koniec = timezone.now()
            sesja_db.save()
        request.session[sesja_klucz] = []
        request.session[sesja_id_klucz] = None
        return render(request, 'learning/brak_fiszek.html', {
            'temat': temat,
            'sesja': sesja_db,
        })

    twoja_odpowiedz = None
    poprawna = None

    if request.method == 'POST':
        twoja_odpowiedz = request.POST.get('twoja_odpowiedz', '').strip()
        poprawna = twoja_odpowiedz.lower() == fiszka.odpowiedz.lower().strip()
        fiszka.zaplanuj_powtorke('znam' if poprawna else 'nie_znam')

        # aktualizuj sesję
        sesja_db.liczba_kart += 1
        if poprawna:
            sesja_db.poprawne += 1
        sesja_db.save()

        ocenione.append(fiszka.pk)
        request.session[sesja_klucz] = ocenione
        fiszka = Fiszka.objects.get(pk=fiszka.pk)

    context = {
        'temat': temat,
        'fiszka': fiszka,
        'twoja_odpowiedz': twoja_odpowiedz,
        'poprawna': poprawna,
        'postep': f"{len(ocenione)}/{temat.liczba_fiszek()}",
        'sesja': sesja_db,
    }
    return render(request, 'learning/powtarzaj.html', context)

@login_required
def ocen_fiszke(request, fiszka_pk):
    fiszka = get_object_or_404(Fiszka, pk=fiszka_pk, temat__uzytkownik=request.user)
    wynik = request.POST.get('wynik')
    if wynik in ['znam', 'nie_znam']:
        fiszka.zaplanuj_powtorke(wynik)
    return redirect('powtarzaj', temat_pk=fiszka.temat.pk)

@login_required
def statystyki_tematu(request, temat_pk):
    temat = get_object_or_404(Temat, pk=temat_pk, uzytkownik=request.user)

    sesje = SesjaPowtorki.objects.filter(
        uzytkownik=request.user, temat=temat
    ).order_by('-data')[:30]

    # dane do wykresu — ostatnie 14 dni
    dzisiaj = timezone.now().date()
    dni = [(dzisiaj - timezone.timedelta(days=i)) for i in range(13, -1, -1)]
    karty_per_dzien = []
    for dzien in dni:
        total = SesjaPowtorki.objects.filter(
            uzytkownik=request.user, temat=temat, data=dzien
        ).aggregate(s=Sum('liczba_kart'))['s'] or 0
        karty_per_dzien.append(total)

    # poziomy fiszek
    poziomy = [0, 0, 0, 0, 0]
    for f in temat.fiszki.all():
        poziomy[f.poziom] += 1

    context = {
        'temat': temat,
        'sesje': sesje,
        'etykiety': [d.strftime('%d.%m') for d in dni],
        'karty_per_dzien': karty_per_dzien,
        'poziomy': poziomy,
        'total_sesji': sesje.count(),
        'total_kart': sum(karty_per_dzien),
    }
    return render(request, 'learning/statystyki.html', context)