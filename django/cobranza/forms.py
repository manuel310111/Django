# cobranza/forms.py

from django import forms

class AbonoForm(forms.Form):
    monto = forms.DecimalField(
        label="Monto a Abonar",
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'placeholder': '0.00', 'step': '0.01'})
    )

class AbonoCapitalForm(forms.Form):
    monto_capital = forms.DecimalField(
        label="Monto a Abonar a Capital",
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'placeholder': '0.00'})
    )