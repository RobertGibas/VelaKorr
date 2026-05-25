from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

class Nawyk(models.Model):
    IKONY = [
        ('trening', 'Trening'),
        ('nauka', 'Nauka'),
        ('woda', 'Woda'),
        ('bieganie', 'Bieganie'),
        ('medytacja', 'Medytacja'),
        ('dieta', 'Dieta'),
        ('sen', 'Sen'),
        ('kodowanie', 'Kodowanie'),
    ]

    uzytkownik = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    nazwa = models.CharField(max_length=100)
    ikona = models.CharField(max_length=50, choices=IKONY, default='')
    opis = models.TextField(blank=True)
    aktywny = models.BooleanField(default=True)
    data_utworzenia = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.ikona} {self.nazwa}"
    
    def czy_zrobiony_dzisiaj(self):
        dzisiaj = timezone.now().date()
        return self.wpisy.filter(data=dzisiaj, zrobiony=True).exists()
    
    def streak(self):
        licznik = 0
        dzien = timezone.now().date()
        while True:
            if self.wpisy.filter(data=dzien, zrobiony=True).exists():
                licznik+=1
                dzien -= timezone.timedelta(days=1)
            else:
                break
        return licznik
    
    class Meta:
        verbose_name_plural = "Nawyki"

class WpisNawyku(models.Model):
    nawyk = models.ForeignKey(Nawyk, on_delete=models.CASCADE, related_name='wpisy')
    data = models.DateField(default=timezone.now)
    zrobiony = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.nawyk} - {self.data} - {'' if self.zrobiony else 'nie'}"
    
    class Meta:
        unique_together = ['nawyk','data']
        verbose_name_plural = 'Wpisy nawykow'
