from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from datetime import date, timedelta

class TestFinancesModels(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="robert", password="pass123")

    def test_kategoria_creation(self):
        from finances.models import Kategoria
        kat = Kategoria.objects.create(nazwa="Jedzenie", uzytkownik=self.user)
        self.assertEqual(kat.nazwa, "Jedzenie")
        self.assertEqual(kat.uzytkownik, self.user)

    def test_kategoria_str(self):
        from finances.models import Kategoria
        kat = Kategoria.objects.create(nazwa="Transport", uzytkownik=self.user)
        self.assertEqual(str(kat), "Transport")

    def test_wydatek_creation(self):
        from finances.models import Kategoria, Wydatek
        kat = Kategoria.objects.create(nazwa="Jedzenie", uzytkownik=self.user)
        wydatek = Wydatek.objects.create(
            uzytkownik=self.user,
            kategoria=kat,
            kwota=50.00,
            tytul="Biedronka",
            typ="wydatek",
        )
        self.assertEqual(wydatek.kwota, 50.00)
        self.assertEqual(wydatek.tytul, "Biedronka")
        self.assertEqual(wydatek.uzytkownik, self.user)

    def test_wydatek_str(self):
        from finances.models import Wydatek
        w = Wydatek.objects.create(uzytkownik=self.user, tytul="Zakupy", kwota=99.99)
        self.assertIn("Zakupy", str(w))

    def test_wydatek_user_isolation(self):
        from finances.models import Kategoria, Wydatek
        other = User.objects.create_user(username="other", password="pass")
        Wydatek.objects.create(uzytkownik=self.user, tytul="Mój", kwota=100)
        Wydatek.objects.create(uzytkownik=other, tytul="Cudzy", kwota=200)
        moje = Wydatek.objects.filter(uzytkownik=self.user)
        self.assertEqual(moje.count(), 1)
        self.assertEqual(moje.first().tytul, "Mój")

    def test_cel_oszczednosciowy_procent(self):
        from finances.models import CelOszczednosciowy
        cel = CelOszczednosciowy.objects.create(
            uzytkownik=self.user,
            nazwa="Wakacje",
            kwota_cel=1000,
            kwota_aktualna=250,
            data_docelowa=date.today() + timedelta(days=90),
        )
        self.assertEqual(cel.procent(), 25)

    def test_cel_oszczednosciowy_pozostalo(self):
        from finances.models import CelOszczednosciowy
        cel = CelOszczednosciowy.objects.create(
            uzytkownik=self.user,
            nazwa="Laptop",
            kwota_cel=3000,
            kwota_aktualna=1000,
            data_docelowa=date.today() + timedelta(days=30),
        )
        self.assertEqual(cel.pozostalo(), 2000)

    def test_limit_kategorii_procent_zero(self):
        """Limit z kwotą 0 nie rzuca ZeroDivisionError"""
        from finances.models import Kategoria, LimitKategorii
        kat = Kategoria.objects.create(nazwa="Test")
        limit = LimitKategorii.objects.create(
            uzytkownik=self.user,
            kategoria=kat,
            limit_kwota=0,
            miesiac=1,
            rok=2026,
        )
        self.assertEqual(limit.procent(), 0)


class TestFinancesViews(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="robert", password="pass123")
        self.client = Client()

    def test_dashboard_requires_login(self):
        response = self.client.get("/finanse/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/logowanie/", response["Location"])

    def test_dashboard_logged_in(self):
        self.client.login(username="robert", password="pass123")
        response = self.client.get("/finanse/")
        self.assertEqual(response.status_code, 200)

class TestHabitsModels(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="robert", password="pass123")

    def test_nawyk_creation(self):
        from habits.models import Nawyk
        nawyk = Nawyk.objects.create(nazwa="Czytanie", uzytkownik=self.user)
        self.assertEqual(nawyk.nazwa, "Czytanie")
        self.assertEqual(nawyk.uzytkownik, self.user)

    def test_nawyk_str(self):
        from habits.models import Nawyk
        nawyk = Nawyk.objects.create(nazwa="Medytacja", uzytkownik=self.user)
        self.assertEqual(str(nawyk), "Medytacja")

    def test_nawyk_czy_zrobiony_dzisiaj_false(self):
        from habits.models import Nawyk
        nawyk = Nawyk.objects.create(nazwa="Bieganie", uzytkownik=self.user)
        self.assertFalse(nawyk.czy_zrobiony_dzisiaj())

    def test_nawyk_czy_zrobiony_dzisiaj_true(self):
        from habits.models import Nawyk, WpisNawyku
        nawyk = Nawyk.objects.create(nazwa="Bieganie", uzytkownik=self.user)
        WpisNawyku.objects.create(nawyk=nawyk, data=date.today(), zrobiony=True)
        self.assertTrue(nawyk.czy_zrobiony_dzisiaj())

    def test_streak_pusty(self):
        from habits.models import Nawyk
        nawyk = Nawyk.objects.create(nazwa="Test", uzytkownik=self.user)
        self.assertEqual(nawyk.streak(), 0)

    def test_streak_jeden_dzien(self):
        from habits.models import Nawyk, WpisNawyku
        nawyk = Nawyk.objects.create(nazwa="Test", uzytkownik=self.user)
        WpisNawyku.objects.create(nawyk=nawyk, data=date.today(), zrobiony=True)
        self.assertEqual(nawyk.streak(), 1)

    def test_wpis_nawyku_unique_per_day(self):
        from habits.models import Nawyk, WpisNawyku
        from django.db import IntegrityError
        nawyk = Nawyk.objects.create(nazwa="Test", uzytkownik=self.user)
        WpisNawyku.objects.create(nawyk=nawyk, data=date.today(), zrobiony=True)
        with self.assertRaises(IntegrityError):
            WpisNawyku.objects.create(nawyk=nawyk, data=date.today(), zrobiony=False)

    def test_nawyk_user_isolation(self):
        from habits.models import Nawyk
        other = User.objects.create_user(username="other", password="pass")
        Nawyk.objects.create(nazwa="Mój nawyk", uzytkownik=self.user)
        Nawyk.objects.create(nazwa="Cudzy nawyk", uzytkownik=other)
        moje = Nawyk.objects.filter(uzytkownik=self.user)
        self.assertEqual(moje.count(), 1)
        self.assertEqual(moje.first().nazwa, "Mój nawyk")

    def test_ostatnie_7_dni_length(self):
        """ostatnie_7_dni zwraca dokładnie 7 wpisów"""
        from habits.models import Nawyk
        nawyk = Nawyk.objects.create(nazwa="Test", uzytkownik=self.user)
        self.assertEqual(len(nawyk.ostatnie_7_dni()), 7)

class TestLearningModels(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="robert", password="pass123")

    def test_temat_creation(self):
        from learning.models import Temat
        temat = Temat.objects.create(nazwa="Python", uzytkownik=self.user)
        self.assertEqual(temat.nazwa, "Python")
        self.assertEqual(temat.uzytkownik, self.user)

    def test_temat_str(self):
        from learning.models import Temat
        temat = Temat.objects.create(nazwa="Django", uzytkownik=self.user)
        self.assertEqual(str(temat), "Django")

    def test_fiszka_creation(self):
        from learning.models import Temat, Fiszka
        temat = Temat.objects.create(nazwa="Python", uzytkownik=self.user)
        fiszka = Fiszka.objects.create(
            temat=temat,
            pytanie="Co to list comprehension?",
            odpowiedz="Skrócony zapis tworzenia listy",
        )
        self.assertEqual(fiszka.pytanie, "Co to list comprehension?")
        self.assertEqual(fiszka.temat, temat)

    def test_fiszka_domyslny_poziom(self):
        from learning.models import Temat, Fiszka
        temat = Temat.objects.create(nazwa="Django", uzytkownik=self.user)
        fiszka = Fiszka.objects.create(temat=temat, pytanie="P?", odpowiedz="O")
        self.assertEqual(fiszka.poziom, 0)

    def test_fiszka_due_today(self):
        from learning.models import Temat, Fiszka
        temat = Temat.objects.create(nazwa="Django", uzytkownik=self.user)
        fiszka = Fiszka.objects.create(temat=temat, pytanie="P?", odpowiedz="O")
        due = fiszka.nastepna_powtorka
        if hasattr(due, 'date'):
            due = due.date()
        self.assertLessEqual(due, date.today())

    def test_fiszka_zaplanuj_znam(self):
        from learning.models import Temat, Fiszka
        temat = Temat.objects.create(nazwa="Django", uzytkownik=self.user)
        fiszka = Fiszka.objects.create(temat=temat, pytanie="P?", odpowiedz="O")
        fiszka.zaplanuj_powtorke('znam')
        self.assertEqual(fiszka.poziom, 1)
        self.assertGreater(fiszka.nastepna_powtorka, date.today())

    def test_fiszka_zaplanuj_nie_znam(self):
        from learning.models import Temat, Fiszka
        temat = Temat.objects.create(nazwa="Django", uzytkownik=self.user)
        fiszka = Fiszka.objects.create(temat=temat, pytanie="P?", odpowiedz="O", poziom=2)
        fiszka.zaplanuj_powtorke('nie_znam')
        self.assertEqual(fiszka.poziom, 1)
        self.assertEqual(fiszka.nastepna_powtorka, date.today() + timedelta(days=1))

    def test_fiszka_poziom_min_zero(self):
        from learning.models import Temat, Fiszka
        temat = Temat.objects.create(nazwa="Django", uzytkownik=self.user)
        fiszka = Fiszka.objects.create(temat=temat, pytanie="P?", odpowiedz="O", poziom=0)
        fiszka.zaplanuj_powtorke('nie_znam')
        self.assertEqual(fiszka.poziom, 0)

    def test_fiszka_poziom_max_cztery(self):
        from learning.models import Temat, Fiszka
        temat = Temat.objects.create(nazwa="Django", uzytkownik=self.user)
        fiszka = Fiszka.objects.create(temat=temat, pytanie="P?", odpowiedz="O", poziom=4)
        fiszka.zaplanuj_powtorke('znam')
        self.assertEqual(fiszka.poziom, 4)

    def test_fiszka_liczba_powtorzen_rosnie(self):
        from learning.models import Temat, Fiszka
        temat = Temat.objects.create(nazwa="Django", uzytkownik=self.user)
        fiszka = Fiszka.objects.create(temat=temat, pytanie="P?", odpowiedz="O")
        fiszka.zaplanuj_powtorke('znam')
        self.assertEqual(fiszka.liczba_powtorzen, 1)
        fiszka.zaplanuj_powtorke('znam')
        self.assertEqual(fiszka.liczba_powtorzen, 2)

    def test_temat_liczba_fiszek(self):
        from learning.models import Temat, Fiszka
        temat = Temat.objects.create(nazwa="Python", uzytkownik=self.user)
        Fiszka.objects.create(temat=temat, pytanie="P1?", odpowiedz="O1")
        Fiszka.objects.create(temat=temat, pytanie="P2?", odpowiedz="O2")
        self.assertEqual(temat.liczba_fiszek(), 2)

    def test_temat_fiszki_do_powtorzenia(self):
        from learning.models import Temat, Fiszka
        temat = Temat.objects.create(nazwa="Python", uzytkownik=self.user)
        Fiszka.objects.create(temat=temat, pytanie="P1?", odpowiedz="O1",
                               nastepna_powtorka=date.today())
        Fiszka.objects.create(temat=temat, pytanie="P2?", odpowiedz="O2",
                               nastepna_powtorka=date.today() + timedelta(days=5))
        self.assertEqual(temat.fiszki_do_powtorzenia(), 1)

    def test_temat_user_isolation(self):
        from learning.models import Temat
        other = User.objects.create_user(username="other", password="pass")
        Temat.objects.create(nazwa="Mój temat", uzytkownik=self.user)
        Temat.objects.create(nazwa="Cudzy temat", uzytkownik=other)
        moje = Temat.objects.filter(uzytkownik=self.user)
        self.assertEqual(moje.count(), 1)
        self.assertEqual(moje.first().nazwa, "Mój temat")

    def test_sesja_powtorki_accuracy(self):
        from learning.models import SesjaPowtorki
        sesja = SesjaPowtorki.objects.create(
            uzytkownik=self.user,
            liczba_kart=10,
            poprawne=8,
        )
        self.assertEqual(sesja.accuracy(), 80)

    def test_sesja_powtorki_accuracy_zero_kart(self):
        from learning.models import SesjaPowtorki
        sesja = SesjaPowtorki.objects.create(uzytkownik=self.user, liczba_kart=0)
        self.assertEqual(sesja.accuracy(), 0)

class TestAuth(TestCase):

    def setUp(self):
        self.client = Client()

    def test_logowanie_poprawne(self):
        User.objects.create_user(username="robert", password="pass123")
        response = self.client.post("/logowanie/", {
            "username": "robert",
            "password": "pass123",
        })
        self.assertEqual(response.status_code, 302)

    def test_logowanie_bledne_haslo(self):
        User.objects.create_user(username="robert", password="pass123")
        response = self.client.post("/logowanie/", {
            "username": "robert",
            "password": "zlehaslo",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_rejestracja(self):
        response = self.client.post("/rejestracja/", {
            "username": "nowyuser",
            "password1": "silnehaslo123!",
            "password2": "silnehaslo123!",
        })
        self.assertTrue(User.objects.filter(username="nowyuser").exists())

    def test_home_requires_login(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/logowanie/", response["Location"])

    def test_home_logged_in(self):
        User.objects.create_user(username="robert", password="pass123")
        self.client.login(username="robert", password="pass123")
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)