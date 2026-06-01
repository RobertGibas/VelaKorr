from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

class Temat(models.Model):
    uzytkownik = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    nazwa = models.CharField(max_length=100)
    opis = models.TextField(blank=True)
    data_utworzenia = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.nazwa

    def liczba_fiszek(self):
        return self.fiszki.count()

    def fiszki_do_powtorzenia(self):
        dzisiaj = timezone.now().date()
        liczba = self.fiszki.filter(nastepna_powtorka__lte=dzisiaj).count()
        return liczba

    class Meta:
        verbose_name_plural = 'Tematy'


class Fiszka(models.Model):
    POZIOMY = [
        (0, 'Nowa'),
        (1, 'Trudna'),
        (2, 'Średnia'),
        (3, 'Łatwa'),
        (4, 'Opanowana'),
    ]

    temat = models.ForeignKey(Temat, on_delete=models.CASCADE, related_name='fiszki')
    pytanie = models.TextField()
    odpowiedz = models.TextField()
    poziom = models.IntegerField(choices=POZIOMY, default=0)
    nastepna_powtorka = models.DateField(default=timezone.now)
    liczba_powtorzen = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.temat} — {self.pytanie[:50]}"

    def zaplanuj_powtorke(self, wynik):
        dzisiaj = timezone.now().date()
        if wynik == 'znam':
            self.poziom = min(self.poziom + 1, 4)
            dni = [1, 3, 7, 14, 30][self.poziom]
        else:
            self.poziom = max(self.poziom - 1, 0)
            dni = 1
        self.nastepna_powtorka = dzisiaj + timezone.timedelta(days=dni)
        self.liczba_powtorzen += 1
        self.save()

    class Meta:
        verbose_name_plural = 'Fiszki'
        ordering = ['nastepna_powtorka']

class SesjaPowtorki(models.Model):
    uzytkownik = models.ForeignKey(User, on_delete=models.CASCADE)
    temat = models.ForeignKey(Temat, on_delete=models.SET_NULL, null=True, blank=True)
    data = models.DateField(auto_now_add=True)
    liczba_kart = models.IntegerField(default=0)
    poprawne = models.IntegerField(default=0)
    czas_start = models.DateTimeField(auto_now_add=True)
    czas_koniec = models.DateTimeField(null=True, blank=True)

    def accuracy(self):
        if self.liczba_kart == 0:
            return 0
        return round(self.poprawne / self.liczba_kart * 100)
    
    def czas_minut(self):
        if not self.czas_koniec:
            return 0
        delta = self.czas_koniec - self.czas_start
        return max(1, round(delta.seconds / 60))
    
    class Meta:
        verbose_name_plural = 'Sesja powtorek'
        ordering = ['-data', '-czas_start']