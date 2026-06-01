from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class KategoriaNawyku(models.Model):
    KOLORY = [
        ('purple', 'Fioletowy'),
        ('blue', 'Niebieski'),
        ('green', 'Zielony'),
        ('red', 'Czerwony'),
        ('orange', 'Pomaranczowy'),
    ]
    nazwa = models.CharField(max_length=100)
    kolor = models.CharField(max_length=20, choices=KOLORY, default='purple')

    def __str__(self):
        return self.nazwa
    
    class Meta:
        verbose_name_plural = 'Kategorie nawykow'

class Nawyk(models.Model):
    uzytkownik = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    nazwa = models.CharField(max_length=100)
    ikona = models.CharField(max_length=50, default='trening')
    opis = models.TextField(blank=True)
    kategoria = models.ForeignKey(KategoriaNawyku, on_delete=models.SET_NULL, null=True, blank=True)
    aktywny = models.BooleanField(default=True)
    data_utworzenia = models.DateField(auto_now_add=True)
    najlepszy_streak = models.IntegerField(default=0)

    def __str__(self):
        return self.nazwa
    
    def czy_zrobiony_dzisiaj(self):
        dzisiaj = timezone.now().date()
        return self.wpisy.filter(data=dzisiaj, zrobiony=True).exists()
    
    def streak(self):
        licznik = 0
        dzien = timezone.now().date()
        while True:
            if self.wpisy.filter(data=dzien, zrobiony=True).exists():
                licznik += 1
                dzien -= timezone.timedelta(days=1)
            else:
                break
        return licznik
    
    def aktualizuj_najlepszy_streak(self):
        aktualny = self.streak()
        if aktualny > self.najlepszy_streak:
            self.najlepszy_streak = aktualny
            self.save()

    def ostatnie_7_dni(self):
        dzisiaj = timezone.now().date()
        wynik = []
        for i in range(6, -1, -1):
            dzien = dzisiaj - timezone.timedelta(days=i)
            wpis = self.wpisy.filter(data=dzien).first()
            wynik.append({
                'data': dzien,
                'zrobiony': wpis.zrobiony if wpis else False,
                'procent': wpis.procent_produktywnosci if wpis else None,
            })
        return wynik
    
    class Meta:
        verbose_name_plural = 'Nawyki'

class WpisNawyku(models.Model):
    nawyk = models.ForeignKey(Nawyk, on_delete=models.CASCADE, related_name='wpisy')
    data = models.DateField(default=timezone.now)
    zrobiony = models.BooleanField(default=False)
    procent_produktywnosci = models.IntegerField(null=True, blank=True)
    notatka = models.TextField(blank=True)

    def __str__(self):
        return f"{self.nawyk} - {self.data}"
    
    class Meta:
        unique_together = ['nawyk', 'data']
        verbose_name_plural = 'Wpisy nawykow'