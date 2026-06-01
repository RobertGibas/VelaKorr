from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from .models import Temat, Fiszka, SesjaPowtorki

class TematModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='test', password='test123')
        self.temat = Temat.objects.create(nazwa='Django', uzytkownik=self.user)

    def test_liczba_fiszek_pusta(self):
        self.assertEqual(self.temat.liczba_fiszek(), 0)

    def test_liczba_fiszek(self):
        Fiszka.objects.create(temat=self.temat, pytanie='Q', odpowiedz='A')
        self.assertEqual(self.temat.liczba_fiszek(), 1)

    def test_fiszki_do_powtorzenia(self):
        dzisiaj = timezone.now().date()
        Fiszka.objects.create(temat=self.temat, pytanie='Q', odpowiedz='A', nastepna_powtorka=dzisiaj)
        self.assertEqual(self.temat.fiszki_do_powtorzenia(), 1)

    def test_fiszki_do_powtorzenia_przyszlosc(self):
        przyszlosc = timezone.now().date() + timezone.timedelta(days=5)
        Fiszka.objects.create(temat=self.temat, pytanie='Q', odpowiedz='A', nastepna_powtorka=przyszlosc)
        self.assertEqual(self.temat.fiszki_do_powtorzenia(), 0)

    def test_str(self):
        self.assertEqual(str(self.temat), 'Django')

class FiszkaModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='test', password='test123')
        self.temat = Temat.objects.create(nazwa='Django', uzytkownik=self.user)
        self.fiszka = Fiszka.objects.create(
            temat=self.temat, pytanie='Co to ORM?', odpowiedz='Mapper'
        )

    def test_poziom_domyslny(self):
        self.assertEqual(self.fiszka.poziom, 0)

    def test_zaplanuj_powtorke_znam(self):
        self.fiszka.zaplanuj_powtorke('znam')
        self.fiszka.refresh_from_db()
        self.assertEqual(self.fiszka.poziom, 1)
        self.assertEqual(self.fiszka.liczba_powtorzen, 1)
        dzisiaj = timezone.now().date()
        self.assertGreater(self.fiszka.nastepna_powtorka, dzisiaj)

    def test_zaplanuj_powtorke_nie_znam(self):
        self.fiszka.poziom = 3
        self.fiszka.save()
        self.fiszka.zaplanuj_powtorke('nie znam')
        self.fiszka.refresh_from_db()
        self.assertEqual(self.fiszka.poziom, 2)

    def test_poziom_nie_spada_ponizej_zera(self):
        self.fiszka.poziom = 0
        self.fiszka.save()
        self.fiszka.zaplanuj_powtorke('nie znam')
        self.fiszka.refresh_from_db()
        self.assertEqual(self.fiszka.poziom, 0)

    def test_poziom_nie_przekracza_4(self):
        self.fiszka.poziom = 4
        self.fiszka.save()
        self.fiszka.zaplanuj_powtorke('znam')
        self.fiszka.refresh_from_db()
        self.assertEqual(self.fiszka.poziom, 4)

class SesjaPowtorkiModelCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='test', password='test123')
        self.temat = Temat.objects.create(nazwa='Django', uzytkownik=self.user)

    def test_accuracy_zero_kart(self):
        sesja = SesjaPowtorki.objects.create(uzytkownik=self.user, temat=self.temat)
        self.assertEqual(sesja.accuracy(), 0)

    def test_accuracy_obliczenie(self):
        sesja = SesjaPowtorki.objects.create(
            uzytkownik=self.user, temat=self.temat,
            liczba_kart=10, poprawne=7
        )
        self.assertEqual(sesja.accuracy(), 70)
    
    def test_accuracy_100(self):
        sesja = SesjaPowtorki.objects.create(
            uzytkownik=self.user, temat=self.temat,
            liczba_kart=5, poprawne=5
        )
        self.assertEqual(sesja.accuracy(), 100)

class LearningViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='test', password='test123')
        self.client.login(username='test', password='test123')
        self.temat = Temat.objects.create(nazwa='Django', uzytkownik=self.user)

    def test_lista_tematow_get(self):
        response = self.client.get(reverse('lista_tematow'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Django')

    def test_lista_tematow_post_dodaj(self):
        response = self.client.post(reverse('lista_tematow'), {
            'nazwa': 'Python', 'opis': ''
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Temat.objects.filter(nazwa='Python', uzytkownik=self.user).exists())

    def test_lista_tematow_wymaga_logowania(self):
        self.client.logout()
        response = self.client.get(reverse('lista_tematow'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/logowanie', response.url)

    def test_lista_fiszek_get(self):
        response = self.client.get(reverse('lista_fiszek', args=[self.temat.pk]))
        self.assertEqual(response.status_code, 200)

    def test_lista_fiszek_post_dodaj(self):
        response = self.client.post(
            reverse('lista_fiszek', args=[self.temat.pk]),
            {'pytanie': 'Co to Django?', 'odpowiedz': 'Framework'}
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Fiszka.objects.filter(pytanie='Co to Django?').exists())

    def test_lista_fiszek_inny_user_404(self):
        inny = User.objects.create_user(username='inny', password='test123')
        temat_innego = Temat.objects.create(nazwa='Cudzy', uzytkownik=inny)
        response = self.client.get(reverse('lista_fiszek', args=[temat_innego.pk]))
        self.assertEqual(response.status_code, 404)

    def test_powtarzaj_brak_fiszek(self):
        response = self.client.get(reverse('powtarzaj', args=[self.temat.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'learning/brak_fiszek.html')

    def test_powtarzaj_z_fiszka(self):
        Fiszka.objects.create(temat=self.temat, pytanie='Q', odpowiedz='A')
        response = self.client.get(reverse('powtarzaj', args=[self.temat.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'learning/powtarzaj.html')
        self.assertContains(response, 'Q')

    def test_powtarzaj_post_poprawna_odpowiedz(self):
        Fiszka.objects.create(temat=self.temat, pytanie='Q', odpowiedz='A')
        response = self.client.post(
            reverse('powtarzaj', args=[self.temat.pk]),
            {'twoja_odpowiedz': 'A'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['poprawna'])

    def test_powtarzaj_post_bledna_odpowiedz(self):
        Fiszka.objects.create(temat=self.temat, pytanie='Q', odpowiedz='A')
        response = self.client.post(
            reverse('powtarzaj', args=[self.temat.pk]),
            {'twoja_odpowiedz': 'ZLE'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['poprawna'])

    def test_sesja_tworzona_przy_powtarzaniu(self):
        Fiszka.objects.create(temat=self.temat, pytanie='Q', odpowiedz='A')
        self.client.get(reverse('powtarzaj', args=[self.temat.pk]))
        self.assertTrue(
            SesjaPowtorki.objects.filter(uzytkownik=self.user, temat=self.temat).exists()
        )

    def test_statystyki_get(self):
        response = self.client.get(reverse('statystyki_tematu', args=[self.temat.pk]))
        self.assertEqual(response.status_code, 200)

    def test_statystyki_inny_user_404(self):
        inny = User.objects.create_user(username='inny', password='test123')
        temat_innego = Temat.objects.create(nazwa='Cudzy', uzytkownik=inny)
        response = self.client.get(reverse('statystyki_tematu', args=[temat_innego.pk]))
        self.assertEqual(response.status_code, 404)