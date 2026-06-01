from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from decimal import Decimal
from .models import Wydatek, Kategoria, LimitKategorii, CelOszczednosciowy, TransakcjaCykliczna


class WydatekModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='test', password='test123')

    def test_str(self):
        w = Wydatek.objects.create(
            uzytkownik=self.user, tytul='Kawa', kwota=Decimal('5.50')
        )
        self.assertIn('Kawa', str(w))
        self.assertIn('5.50', str(w))

    def test_domyslny_typ_wydatek(self):
        w = Wydatek.objects.create(
            uzytkownik=self.user, tytul='Test', kwota=Decimal('10.00')
        )
        self.assertEqual(w.typ, 'wydatek')

    def test_ordering_po_dacie_malejaco(self):
        wydatki = Wydatek.objects.filter(uzytkownik=self.user).order_by('-data')
        self.assertIsNotNone(wydatki)
        from finances.models import Wydatek as W
        self.assertEqual(W._meta.ordering, ['-data'])


class LimitKategoriiModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='test', password='test123')
        self.kat = Kategoria.objects.create(nazwa='Jedzenie')
        self.dzisiaj = timezone.now().date()

    def test_wydano_zero_bez_transakcji(self):
        limit = LimitKategorii.objects.create(
            uzytkownik=self.user, kategoria=self.kat,
            limit_kwota=Decimal('500.00'),
            miesiac=self.dzisiaj.month, rok=self.dzisiaj.year
        )
        self.assertEqual(limit.wydano(), 0)

    def test_wydano_sumuje_wydatki(self):
        limit = LimitKategorii.objects.create(
            uzytkownik=self.user, kategoria=self.kat,
            limit_kwota=Decimal('500.00'),
            miesiac=self.dzisiaj.month, rok=self.dzisiaj.year
        )
        Wydatek.objects.create(
            uzytkownik=self.user, tytul='Obiad', kwota=Decimal('100.00'),
            typ='wydatek', kategoria=self.kat
        )
        Wydatek.objects.create(
            uzytkownik=self.user, tytul='Kolacja', kwota=Decimal('50.00'),
            typ='wydatek', kategoria=self.kat
        )
        self.assertEqual(limit.wydano(), 150.0)

    def test_wydano_nie_liczy_przychodow(self):
        limit = LimitKategorii.objects.create(
            uzytkownik=self.user, kategoria=self.kat,
            limit_kwota=Decimal('500.00'),
            miesiac=self.dzisiaj.month, rok=self.dzisiaj.year
        )
        Wydatek.objects.create(
            uzytkownik=self.user, tytul='Premia', kwota=Decimal('200.00'),
            typ='przychod', kategoria=self.kat
        )
        self.assertEqual(limit.wydano(), 0)

    def test_procent_obliczenie(self):
        limit = LimitKategorii.objects.create(
            uzytkownik=self.user, kategoria=self.kat,
            limit_kwota=Decimal('200.00'),
            miesiac=self.dzisiaj.month, rok=self.dzisiaj.year
        )
        Wydatek.objects.create(
            uzytkownik=self.user, tytul='Test', kwota=Decimal('100.00'),
            typ='wydatek', kategoria=self.kat
        )
        self.assertEqual(limit.procent(), 50)

    def test_procent_max_100(self):
        limit = LimitKategorii.objects.create(
            uzytkownik=self.user, kategoria=self.kat,
            limit_kwota=Decimal('50.00'),
            miesiac=self.dzisiaj.month, rok=self.dzisiaj.year
        )
        Wydatek.objects.create(
            uzytkownik=self.user, tytul='Test', kwota=Decimal('200.00'),
            typ='wydatek', kategoria=self.kat
        )
        self.assertEqual(limit.procent(), 100)

    def test_pozostalo(self):
        limit = LimitKategorii.objects.create(
            uzytkownik=self.user, kategoria=self.kat,
            limit_kwota=Decimal('300.00'),
            miesiac=self.dzisiaj.month, rok=self.dzisiaj.year
        )
        Wydatek.objects.create(
            uzytkownik=self.user, tytul='Test', kwota=Decimal('100.00'),
            typ='wydatek', kategoria=self.kat
        )
        self.assertEqual(limit.pozostalo(), 200.0)


class CelOszczednosciowyModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='test', password='test123')
        self.przyszlosc = timezone.now().date() + timezone.timedelta(days=365)

    def test_procent_obliczenie(self):
        cel = CelOszczednosciowy.objects.create(
            uzytkownik=self.user, nazwa='Wakacje',
            kwota_cel=Decimal('1000.00'),
            kwota_aktualna=Decimal('250.00'),
            data_docelowa=self.przyszlosc
        )
        self.assertEqual(cel.procent(), 25)

    def test_procent_max_100(self):
        cel = CelOszczednosciowy.objects.create(
            uzytkownik=self.user, nazwa='Wakacje',
            kwota_cel=Decimal('100.00'),
            kwota_aktualna=Decimal('200.00'),
            data_docelowa=self.przyszlosc
        )
        self.assertEqual(cel.procent(), 100)

    def test_pozostalo(self):
        cel = CelOszczednosciowy.objects.create(
            uzytkownik=self.user, nazwa='Wakacje',
            kwota_cel=Decimal('1000.00'),
            kwota_aktualna=Decimal('300.00'),
            data_docelowa=self.przyszlosc
        )
        self.assertEqual(cel.pozostalo(), 700.0)

    def test_miesiace_do_celu_przeszlosc(self):
        przeszlosc = timezone.now().date() - timezone.timedelta(days=30)
        cel = CelOszczednosciowy.objects.create(
            uzytkownik=self.user, nazwa='Test',
            kwota_cel=Decimal('100.00'),
            data_docelowa=przeszlosc
        )
        self.assertEqual(cel.miesiace_do_celu(), 0)

    def test_str(self):
        cel = CelOszczednosciowy.objects.create(
            uzytkownik=self.user, nazwa='Auto',
            kwota_cel=Decimal('10000.00'),
            data_docelowa=self.przyszlosc
        )
        self.assertEqual(str(cel), 'Auto')


class DodajTransakcjeCykliczneTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='test', password='test123')

    def test_dodaje_przy_pierwszym_uruchomieniu(self):
        TransakcjaCykliczna.objects.create(
            uzytkownik=self.user, tytul='Czynsz',
            kwota=Decimal('800.00'), typ='wydatek',
            czestotliwosc='miesieczna', dzien_miesiaca=1,
            ostatnie_dodanie=None
        )
        from .views import dodaj_transakcje_cykliczne
        dodaj_transakcje_cykliczne(self.user)
        self.assertTrue(
            Wydatek.objects.filter(uzytkownik=self.user, tytul='Czynsz').exists()
        )

    def test_nie_dodaje_drugi_raz_w_tym_samym_miesiacu(self):
        dzisiaj = timezone.now().date()
        TransakcjaCykliczna.objects.create(
            uzytkownik=self.user, tytul='Czynsz',
            kwota=Decimal('800.00'), typ='wydatek',
            czestotliwosc='miesieczna', dzien_miesiaca=1,
            ostatnie_dodanie=dzisiaj
        )
        from .views import dodaj_transakcje_cykliczne
        dodaj_transakcje_cykliczne(self.user)
        self.assertEqual(
            Wydatek.objects.filter(uzytkownik=self.user, tytul='Czynsz').count(), 0
        )

    def test_tygodniowa_po_7_dniach(self):
        osiem_dni_temu = timezone.now().date() - timezone.timedelta(days=8)
        TransakcjaCykliczna.objects.create(
            uzytkownik=self.user, tytul='Subskrypcja',
            kwota=Decimal('20.00'), typ='wydatek',
            czestotliwosc='tygodniowa', dzien_miesiaca=1,
            ostatnie_dodanie=osiem_dni_temu
        )
        from .views import dodaj_transakcje_cykliczne
        dodaj_transakcje_cykliczne(self.user)
        self.assertTrue(
            Wydatek.objects.filter(uzytkownik=self.user, tytul='Subskrypcja').exists()
        )


class FinancesViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='test', password='test123')
        self.client.login(username='test', password='test123')

    def test_dashboard_get(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_dashboard_wymaga_logowania(self):
        self.client.logout()
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/logowanie', response.url)

    def test_dashboard_post_dodaj_wydatek(self):
        response = self.client.post(reverse('dashboard'), {
            'tytul': 'Kawa', 'kwota': '5.50',
            'typ': 'wydatek', 'notatka': '',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Wydatek.objects.filter(uzytkownik=self.user, tytul='Kawa').exists()
        )

    def test_dashboard_post_dodaj_przychod(self):
        self.client.post(reverse('dashboard'), {
            'tytul': 'Wyplata', 'kwota': '5000.00',
            'typ': 'przychod', 'notatka': '',
        })
        self.assertTrue(
            Wydatek.objects.filter(
                uzytkownik=self.user, tytul='Wyplata', typ='przychod'
            ).exists()
        )

    def test_dashboard_suma_wydatkow_w_context(self):
        Wydatek.objects.create(
            uzytkownik=self.user, tytul='A',
            kwota=Decimal('100.00'), typ='wydatek'
        )
        Wydatek.objects.create(
            uzytkownik=self.user, tytul='B',
            kwota=Decimal('50.00'), typ='wydatek'
        )
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.context['suma_wydatkow'], 150.0)

    def test_dashboard_bilans(self):
        Wydatek.objects.create(
            uzytkownik=self.user, tytul='Wyplata',
            kwota=Decimal('3000.00'), typ='przychod'
        )
        Wydatek.objects.create(
            uzytkownik=self.user, tytul='Czynsz',
            kwota=Decimal('1000.00'), typ='wydatek'
        )
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.context['bilans'], 2000.0)

    def test_dashboard_nie_pokazuje_danych_innych_uzytkownikow(self):
        inny = User.objects.create_user(username='inny', password='test123')
        Wydatek.objects.create(
            uzytkownik=inny, tytul='Cudzy wydatek',
            kwota=Decimal('999.00'), typ='wydatek'
        )
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.context['suma_wydatkow'], 0)

    def test_edytuj_wydatek_get(self):
        w = Wydatek.objects.create(
            uzytkownik=self.user, tytul='Kawa', kwota=Decimal('5.00')
        )
        response = self.client.get(reverse('edytuj_wydatek', args=[w.pk]))
        self.assertEqual(response.status_code, 200)

    def test_edytuj_wydatek_inny_user_404(self):
        inny = User.objects.create_user(username='inny', password='test123')
        w = Wydatek.objects.create(
            uzytkownik=inny, tytul='Cudzy', kwota=Decimal('5.00')
        )
        response = self.client.get(reverse('edytuj_wydatek', args=[w.pk]))
        self.assertEqual(response.status_code, 404)

    def test_usun_wydatek_post(self):
        w = Wydatek.objects.create(
            uzytkownik=self.user, tytul='Do usuniecia', kwota=Decimal('5.00')
        )
        self.client.post(reverse('usun_wydatek', args=[w.pk]))
        self.assertFalse(Wydatek.objects.filter(pk=w.pk).exists())

    def test_usun_wydatek_inny_user_404(self):
        inny = User.objects.create_user(username='inny', password='test123')
        w = Wydatek.objects.create(
            uzytkownik=inny, tytul='Cudzy', kwota=Decimal('5.00')
        )
        response = self.client.post(reverse('usun_wydatek', args=[w.pk]))
        self.assertEqual(response.status_code, 404)

    def test_eksport_csv(self):
        Wydatek.objects.create(
            uzytkownik=self.user, tytul='Kawa', kwota=Decimal('5.00')
        )
        response = self.client.get(reverse('eksport_csv'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/csv')
        self.assertIn(b'Kawa', response.content)

    def test_cel_oszczednosciowy_dodaj(self):
        przyszlosc = (timezone.now().date() + timezone.timedelta(days=365)).strftime('%Y-%m-%d')
        self.client.post(reverse('cele_oszczednosciowe'), {
            'nazwa': 'Wakacje', 'kwota_cel': '2000.00',
            'data_docelowa': przyszlosc,
        })
        self.assertTrue(
            CelOszczednosciowy.objects.filter(
                uzytkownik=self.user, nazwa='Wakacje'
            ).exists()
        )

    def test_aktualizuj_cel(self):
        przyszlosc = timezone.now().date() + timezone.timedelta(days=365)
        cel = CelOszczednosciowy.objects.create(
            uzytkownik=self.user, nazwa='Auto',
            kwota_cel=Decimal('10000.00'),
            data_docelowa=przyszlosc
        )
        self.client.post(reverse('aktualizuj_cel', args=[cel.pk]), {
            'kwota_aktualna': '1500.00'
        })
        cel.refresh_from_db()
        self.assertEqual(float(cel.kwota_aktualna), 1500.0)

    def test_usun_cel(self):
        przyszlosc = timezone.now().date() + timezone.timedelta(days=365)
        cel = CelOszczednosciowy.objects.create(
            uzytkownik=self.user, nazwa='Do usuniecia',
            kwota_cel=Decimal('1000.00'),
            data_docelowa=przyszlosc
        )
        self.client.post(reverse('usun_cel', args=[cel.pk]))
        self.assertFalse(CelOszczednosciowy.objects.filter(pk=cel.pk).exists())