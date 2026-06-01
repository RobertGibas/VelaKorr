from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from .models import Nawyk, WpisNawyku, KategoriaNawyku


class NawykModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='test', password='test123')
        self.nawyk = Nawyk.objects.create(nazwa='Trening', uzytkownik=self.user)

    def test_str(self):
        self.assertEqual(str(self.nawyk), 'Trening')

    def test_domyslny_aktywny(self):
        self.assertTrue(self.nawyk.aktywny)

    def test_domyslny_najlepszy_streak(self):
        self.assertEqual(self.nawyk.najlepszy_streak, 0)

    def test_czy_zrobiony_dzisiaj_false(self):
        self.assertFalse(self.nawyk.czy_zrobiony_dzisiaj())

    def test_czy_zrobiony_dzisiaj_true(self):
        dzisiaj = timezone.now().date()
        WpisNawyku.objects.create(nawyk=self.nawyk, data=dzisiaj, zrobiony=True)
        self.assertTrue(self.nawyk.czy_zrobiony_dzisiaj())

    def test_czy_zrobiony_dzisiaj_false_gdy_niezrobiony(self):
        dzisiaj = timezone.now().date()
        WpisNawyku.objects.create(nawyk=self.nawyk, data=dzisiaj, zrobiony=False)
        self.assertFalse(self.nawyk.czy_zrobiony_dzisiaj())

    def test_streak_zero_bez_wpisow(self):
        self.assertEqual(self.nawyk.streak(), 0)

    def test_streak_jeden_dzien(self):
        dzisiaj = timezone.now().date()
        WpisNawyku.objects.create(nawyk=self.nawyk, data=dzisiaj, zrobiony=True)
        self.assertEqual(self.nawyk.streak(), 1)

    def test_streak_kilka_dni_z_rzędu(self):
        dzisiaj = timezone.now().date()
        for i in range(3):
            WpisNawyku.objects.create(
                nawyk=self.nawyk,
                data=dzisiaj - timezone.timedelta(days=i),
                zrobiony=True
            )
        self.assertEqual(self.nawyk.streak(), 3)

    def test_streak_przerywa_sie_przy_przerwie(self):
        dzisiaj = timezone.now().date()
        WpisNawyku.objects.create(nawyk=self.nawyk, data=dzisiaj, zrobiony=True)
        # dzień temu brak wpisu
        WpisNawyku.objects.create(
            nawyk=self.nawyk,
            data=dzisiaj - timezone.timedelta(days=2),
            zrobiony=True
        )
        self.assertEqual(self.nawyk.streak(), 1)

    def test_aktualizuj_najlepszy_streak(self):
        dzisiaj = timezone.now().date()
        for i in range(5):
            WpisNawyku.objects.create(
                nawyk=self.nawyk,
                data=dzisiaj - timezone.timedelta(days=i),
                zrobiony=True
            )
        self.nawyk.aktualizuj_najlepszy_streak()
        self.nawyk.refresh_from_db()
        self.assertEqual(self.nawyk.najlepszy_streak, 5)

    def test_aktualizuj_najlepszy_streak_nie_zmniejsza(self):
        self.nawyk.najlepszy_streak = 10
        self.nawyk.save()
        dzisiaj = timezone.now().date()
        WpisNawyku.objects.create(nawyk=self.nawyk, data=dzisiaj, zrobiony=True)
        self.nawyk.aktualizuj_najlepszy_streak()
        self.nawyk.refresh_from_db()
        self.assertEqual(self.nawyk.najlepszy_streak, 10)

    def test_ostatnie_7_dni_zwraca_7_elementow(self):
        wynik = self.nawyk.ostatnie_7_dni()
        self.assertEqual(len(wynik), 7)

    def test_ostatnie_7_dni_struktura(self):
        wynik = self.nawyk.ostatnie_7_dni()
        for dzien in wynik:
            self.assertIn('data', dzien)
            self.assertIn('zrobiony', dzien)
            self.assertIn('procent', dzien)

    def test_ostatnie_7_dni_pokazuje_zrobiony(self):
        dzisiaj = timezone.now().date()
        WpisNawyku.objects.create(nawyk=self.nawyk, data=dzisiaj, zrobiony=True)
        wynik = self.nawyk.ostatnie_7_dni()
        self.assertTrue(wynik[-1]['zrobiony'])

    def test_ostatnie_7_dni_false_bez_wpisu(self):
        wynik = self.nawyk.ostatnie_7_dni()
        for dzien in wynik:
            self.assertFalse(dzien['zrobiony'])


class WpisNawykuModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='test', password='test123')
        self.nawyk = Nawyk.objects.create(nazwa='Trening', uzytkownik=self.user)

    def test_str(self):
        dzisiaj = timezone.now().date()
        wpis = WpisNawyku.objects.create(nawyk=self.nawyk, data=dzisiaj)
        self.assertIn('Trening', str(wpis))

    def test_unique_together(self):
        from django.db import IntegrityError
        dzisiaj = timezone.now().date()
        WpisNawyku.objects.create(nawyk=self.nawyk, data=dzisiaj)
        with self.assertRaises(IntegrityError):
            WpisNawyku.objects.create(nawyk=self.nawyk, data=dzisiaj)

    def test_domyslnie_niezrobiony(self):
        dzisiaj = timezone.now().date()
        wpis = WpisNawyku.objects.create(nawyk=self.nawyk, data=dzisiaj)
        self.assertFalse(wpis.zrobiony)


class HabitsViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='test', password='test123')
        self.client.login(username='test', password='test123')

    def test_lista_nawykow_get(self):
        response = self.client.get(reverse('lista_nawykow'))
        self.assertEqual(response.status_code, 200)

    def test_lista_nawykow_wymaga_logowania(self):
        self.client.logout()
        response = self.client.get(reverse('lista_nawykow'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/logowanie', response.url)

    def test_lista_nawykow_pokazuje_nawyki_usera(self):
        Nawyk.objects.create(nazwa='Bieganie', uzytkownik=self.user)
        response = self.client.get(reverse('lista_nawykow'))
        self.assertContains(response, 'Bieganie')

    def test_lista_nawykow_nie_pokazuje_nawykow_innych(self):
        inny = User.objects.create_user(username='inny', password='test123')
        Nawyk.objects.create(nazwa='Cudzy nawyk', uzytkownik=inny)
        response = self.client.get(reverse('lista_nawykow'))
        self.assertNotContains(response, 'Cudzy nawyk')

    def test_lista_nawykow_nie_pokazuje_nieaktywnych(self):
        Nawyk.objects.create(nazwa='Stary', uzytkownik=self.user, aktywny=False)
        response = self.client.get(reverse('lista_nawykow'))
        self.assertNotContains(response, 'Stary')

    def test_dodaj_nawyk(self):
        self.client.post(reverse('dodaj_nawyk'), {
            'nazwa': 'Medytacja', 'ikona': 'medytacja', 'opis': ''
        })
        self.assertTrue(
            Nawyk.objects.filter(nazwa='Medytacja', uzytkownik=self.user).exists()
        )

    def test_dodaj_nawyk_bez_nazwy_nie_tworzy(self):
        self.client.post(reverse('dodaj_nawyk'), {'nazwa': '', 'ikona': 'trening'})
        self.assertEqual(Nawyk.objects.filter(uzytkownik=self.user).count(), 0)

    def test_dodaj_nawyk_z_kategoria(self):
        kat = KategoriaNawyku.objects.create(nazwa='Zdrowie')
        self.client.post(reverse('dodaj_nawyk'), {
            'nazwa': 'Bieganie', 'ikona': 'bieganie', 'kategoria': kat.pk
        })
        nawyk = Nawyk.objects.get(nazwa='Bieganie', uzytkownik=self.user)
        self.assertEqual(nawyk.kategoria, kat)

    def test_toggle_nawyk_na_zrobiony(self):
        nawyk = Nawyk.objects.create(nazwa='Trening', uzytkownik=self.user)
        dzisiaj = timezone.now().date()
        wpis = WpisNawyku.objects.create(nawyk=nawyk, data=dzisiaj, zrobiony=False)
        self.client.get(reverse('toggle_nawyk', args=[nawyk.pk]))
        wpis.refresh_from_db()
        self.assertTrue(wpis.zrobiony)

    def test_toggle_nawyk_na_niezrobiony(self):
        nawyk = Nawyk.objects.create(nazwa='Trening', uzytkownik=self.user)
        dzisiaj = timezone.now().date()
        wpis = WpisNawyku.objects.create(nawyk=nawyk, data=dzisiaj, zrobiony=True)
        self.client.get(reverse('toggle_nawyk', args=[nawyk.pk]))
        wpis.refresh_from_db()
        self.assertFalse(wpis.zrobiony)

    def test_toggle_nawyk_inny_user_404(self):
        inny = User.objects.create_user(username='inny', password='test123')
        nawyk = Nawyk.objects.create(nazwa='Cudzy', uzytkownik=inny)
        dzisiaj = timezone.now().date()
        WpisNawyku.objects.create(nawyk=nawyk, data=dzisiaj, zrobiony=False)
        response = self.client.get(reverse('toggle_nawyk', args=[nawyk.pk]))
        self.assertEqual(response.status_code, 404)

    def test_zapisz_produktywnosc(self):
        nawyk = Nawyk.objects.create(nazwa='Trening', uzytkownik=self.user)
        self.client.post(reverse('zapisz_produktywnosc', args=[nawyk.pk]), {
            'procent': '80', 'notatka': 'Dobry trening'
        })
        dzisiaj = timezone.now().date()
        wpis = WpisNawyku.objects.get(nawyk=nawyk, data=dzisiaj)
        self.assertEqual(wpis.procent_produktywnosci, 80)
        self.assertEqual(wpis.notatka, 'Dobry trening')

    def test_zapisz_produktywnosc_inny_user_404(self):
        inny = User.objects.create_user(username='inny', password='test123')
        nawyk = Nawyk.objects.create(nazwa='Cudzy', uzytkownik=inny)
        response = self.client.post(reverse('zapisz_produktywnosc', args=[nawyk.pk]), {
            'procent': '50'
        })
        self.assertEqual(response.status_code, 404)

    def test_usun_nawyk_deaktywuje(self):
        nawyk = Nawyk.objects.create(nazwa='Stary', uzytkownik=self.user)
        self.client.post(reverse('usun_nawyk', args=[nawyk.pk]))
        nawyk.refresh_from_db()
        self.assertFalse(nawyk.aktywny)

    def test_usun_nawyk_inny_user_404(self):
        inny = User.objects.create_user(username='inny', password='test123')
        nawyk = Nawyk.objects.create(nazwa='Cudzy', uzytkownik=inny)
        response = self.client.post(reverse('usun_nawyk', args=[nawyk.pk]))
        self.assertEqual(response.status_code, 404)