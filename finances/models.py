from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Kategoria(models.Model):
    nazwa = models.CharField(max_length=100)
    ikona = models.CharField(max_length=10, default='')
    uzytkownik = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return self.nazwa
    
    class Meta:
        verbose_name_plural = 'Kategorie'


class Wydatek(models.Model):
    TYPY=[
        ('wydatek', 'Wydatek'),
        ('przychod', 'Przychod'),
    ]

    uzytkownik = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    tytul = models.CharField(max_length=200)
    kwota = models.DecimalField(max_digits=10, decimal_places=2)
    typ = models.CharField(max_length=10, choices=TYPY, default='wydatek')
    kategoria = models.ForeignKey(Kategoria, on_delete=models.SET_NULL, null=True)
    data = models.DateField(auto_now_add=True)
    notatka = models.TextField(blank=True)

    def __str__(self):
        return f"{self.tytul} - {self.kwota} zł"
    
    class Meta:
        ordering = ['-data']
        verbose_name_plural = 'Wydatki'