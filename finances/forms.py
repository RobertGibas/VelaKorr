from django import forms
from .models import Wydatek, Kategoria

class WydatekForm(forms.ModelForm):
    class Meta:
        model = Wydatek
        fields = ['tytul', 'kwota', 'typ', 'kategoria', 'notatka']
        widgets = {
            'tytul': forms.TextInput(attrs={
                'placeholder': 'np. Zakupy w Biedronce',
                'style': 'width:100%; padding:8px; margin:5px 0;'
            }),
            'kwota': forms.NumberInput(attrs={
                'placeholder': '0.00',
                'style': 'width:100%; padding:8px; margin:5px 0;'
            }),
            'typ': forms.Select(attrs={
                'style': 'width:100%; padding:8px; margin:5px 0;'
            }),
            'kategoria': forms.Select(attrs={
                'style': 'width:100%; padding:8px; margin:5px 0;'
            }),
            'notatka': forms.Textarea(attrs={
                'placeholder': 'Opcjonalna notatka...',
                'rows': 2,
                'style': 'width:100%; padding:8px; margin:5px 0;'
            }),
        }