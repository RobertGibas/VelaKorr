from django import forms
from .models import Wydatek, Kategoria, LimitKategorii, CelOszczednosciowy, TransakcjaCykliczna

class WydatekForm(forms.ModelForm):
    class Meta:
        model = Wydatek
        fields = ['tytul', 'kwota', 'typ', 'kategoria', 'notatka']
        widgets = {
            'tytul': forms.TextInput(attrs={'placeholder': 'np. Zakupy w Biedronce'}),
            'kwota': forms.NumberInput(attrs={'placeholder': '0.00', 'step': '0.01'}),
            'typ': forms.Select(),
            'kategoria': forms.Select(),
            'notatka': forms.Textarea(attrs={'placeholder': 'Opcjonalna notatka...', 'rows': 2}),
        }


class LimitKategoriiForm(forms.ModelForm):
    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['kategoria'].queryset = Kategoria.objects.all()

    class Meta:
        model = LimitKategorii
        fields = ['kategoria', 'limit_kwota', 'miesiac', 'rok']
        widgets = {
            'kategoria': forms.Select(),
            'limit_kwota': forms.NumberInput(attrs={'placeholder': '0.00', 'step': '0.01'}),
            'miesiac': forms.HiddenInput(),
            'rok': forms.HiddenInput(),
        }


class CelOszczednosciowyForm(forms.ModelForm):
    class Meta:
        model = CelOszczednosciowy
        fields = ['nazwa', 'kwota_cel', 'data_docelowa']
        widgets = {
            'nazwa': forms.TextInput(attrs={'placeholder': 'np. Wakacje, Laptop'}),
            'kwota_cel': forms.NumberInput(attrs={'placeholder': '0.00', 'step': '0.01'}),
            'data_docelowa': forms.DateInput(attrs={'type': 'date'}),
        }
    def clean_data_docelowa(self):
        data = self.cleaned_data.get('data_docelowa')
        from django.utils import timezone
        if data and data <= timezone.now().date():
            raise forms.ValidationError('Data docelowa musi byc w przyszlosci.')
        return data


class TransakcjaCyklicznaForm(forms.ModelForm):
    class Meta:
        model = TransakcjaCykliczna
        fields = ['tytul', 'kwota', 'typ', 'kategoria', 'czestotliwosc', 'dzien_miesiaca']
        widgets = {
            'tytul': forms.TextInput(attrs={'placeholder': 'np. Czynsz, Netflix'}),
            'kwota': forms.NumberInput(attrs={'placeholder': '0.00', 'step': '0.01'}),
            'typ': forms.Select(),
            'kategoria': forms.Select(),
            'czestotliwosc': forms.Select(),
            'dzien_miesiaca': forms.NumberInput(attrs={'min': 1, 'max': 31}),
        }


class FiltrTransakcjiForm(forms.Form):
    szukaj = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Szukaj transakcji...'})
    )
    typ = forms.ChoiceField(
        required=False,
        choices=[('', 'Wszystkie'), ('wydatek', 'Wydatki'), ('przychod', 'Przychody')]
    )
    kategoria = forms.ModelChoiceField(
        required=False,
        queryset=Kategoria.objects.none(),
        empty_label='Wszystkie kategorie'
    )
    data_od = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    data_do = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'})
    )

    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['kategoria'].queryset = Kategoria.objects.all()