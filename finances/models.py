from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Kategoria(models.Model):
    nazwa = models.CharField(max_length=100)
    ikona = models.CharField(max_length=10, default='')
    uzytkownik = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.nazwa

    class Meta:
        verbose_name_plural = 'Kategorie'


class Wydatek(models.Model):
    TYPY = [
        ('wydatek', 'Wydatek'),
        ('przychod', 'Przychod'),
    ]
    uzytkownik = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    tytul = models.CharField(max_length=200)
    kwota = models.DecimalField(max_digits=10, decimal_places=2)
    typ = models.CharField(max_length=10, choices=TYPY, default='wydatek')
    kategoria = models.ForeignKey(Kategoria, on_delete=models.SET_NULL, null=True, blank=True)
    data = models.DateField(auto_now_add=True)
    notatka = models.TextField(blank=True)
    jest_cykliczny = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.tytul} - {self.kwota} zl"

    class Meta:
        ordering = ['-data']
        verbose_name_plural = 'Wydatki'


class LimitKategorii(models.Model):
    uzytkownik = models.ForeignKey(User, on_delete=models.CASCADE)
    kategoria = models.ForeignKey(Kategoria, on_delete=models.CASCADE)
    limit_kwota = models.DecimalField(max_digits=10, decimal_places=2)
    miesiac = models.IntegerField()
    rok = models.IntegerField()

    def wydano(self):
        from django.db.models import Sum
        wynik = Wydatek.objects.filter(
            uzytkownik=self.uzytkownik,
            kategoria=self.kategoria,
            typ='wydatek',
            data__month=self.miesiac,
            data__year=self.rok,
        ).aggregate(Sum('kwota'))['kwota__sum'] or 0
        return round(float(wynik), 2)

    def procent(self):
        if self.limit_kwota == 0:
            return 0
        return min(round((self.wydano() / float(self.limit_kwota)) * 100), 100)

    def pozostalo(self):
        return round(float(self.limit_kwota) - self.wydano(), 2)

    def __str__(self):
        return f"{self.kategoria} - {self.miesiac}/{self.rok}"

    class Meta:
        unique_together = ['uzytkownik', 'kategoria', 'miesiac', 'rok']
        verbose_name_plural = 'Limity kategorii'


class CelOszczednosciowy(models.Model):
    uzytkownik = models.ForeignKey(User, on_delete=models.CASCADE)
    nazwa = models.CharField(max_length=200)
    kwota_cel = models.DecimalField(max_digits=10, decimal_places=2)
    kwota_aktualna = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    data_docelowa = models.DateField()
    aktywny = models.BooleanField(default=True)

    def procent(self):
        if self.kwota_cel == 0:
            return 0
        return min(round((float(self.kwota_aktualna) / float(self.kwota_cel)) * 100), 100)

    def pozostalo(self):
        return round(float(self.kwota_cel) - float(self.kwota_aktualna), 2)

    def miesiace_do_celu(self):
        dzisiaj = timezone.now().date()
        if self.data_docelowa <= dzisiaj:
            return 0
        delta = (self.data_docelowa.year - dzisiaj.year) * 12
        delta += self.data_docelowa.month - dzisiaj.month
        return max(delta, 1)

    def miesieczna_skladka(self):
        miesiace = self.miesiace_do_celu()
        if miesiace == 0:
            return 0
        return round(self.pozostalo() / miesiace, 2)

    def __str__(self):
        return self.nazwa

    class Meta:
        verbose_name_plural = 'Cele oszczednosciowe'


class TransakcjaCykliczna(models.Model):
    CZESTOTLIWOSCI = [
        ('miesieczna', 'Miesieczna'),
        ('tygodniowa', 'Tygodniowa'),
        ('roczna', 'Roczna'),
    ]
    uzytkownik = models.ForeignKey(User, on_delete=models.CASCADE)
    tytul = models.CharField(max_length=200)
    kwota = models.DecimalField(max_digits=10, decimal_places=2)
    typ = models.CharField(max_length=10, choices=[('wydatek','Wydatek'),('przychod','Przychod')], default='wydatek')
    kategoria = models.ForeignKey(Kategoria, on_delete=models.SET_NULL, null=True, blank=True)
    czestotliwosc = models.CharField(max_length=20, choices=CZESTOTLIWOSCI, default='miesieczna')
    dzien_miesiaca = models.IntegerField(default=1)
    aktywna = models.BooleanField(default=True)
    ostatnie_dodanie = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.tytul} ({self.czestotliwosc})"

    class Meta:
        verbose_name_plural = 'Transakcje cykliczne'