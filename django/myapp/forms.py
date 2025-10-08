from django import forms
from .models import Prestamo, Cliente, Movimiento
import datetime
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class PrestamoForm(forms.ModelForm):
    cliente = forms.ModelChoiceField(
        queryset=Cliente.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        label='Cliente'
    )
    
    class Meta:
        model = Prestamo
        fields = [
            'cliente',
            'fecha_entrega', 
            'monto', 
            'tasa_interes', 
            'forma_pago',
            'tipo_pago', 
            'numero_cuotas', 
            'interes_mora'
        ]
        widgets = {
            'fecha_entrega': forms.DateInput(
                attrs={
                    'type': 'date', 
                    'class': 'form-control',
                    'value': datetime.date.today().strftime('%Y-%m-%d')
                }
            ),
            'monto': forms.NumberInput(attrs={'class': 'form-control calculable'}),
            'tasa_interes': forms.NumberInput(attrs={'class': 'form-control calculable'}),
            'forma_pago': forms.Select(attrs={'class': 'form-control calculable'}),
            'tipo_pago': forms.Select(attrs={'class': 'form-control calculable'}),
            'numero_cuotas': forms.NumberInput(attrs={'class': 'form-control calculable'}),
            'interes_mora': forms.NumberInput(attrs={'class': 'form-control calculable'}),
        }
        labels = {
            'fecha_entrega': 'Fecha de Entrega',
            'monto': 'Monto del Préstamo',
            'tasa_interes': 'Tasa de Interés (%)',
            'forma_pago': 'Frecuencia de Pago',
            'tipo_pago': 'Tipo de Pago',
            'numero_cuotas': 'Número de Cuotas',
            'interes_mora': 'Interés por Mora (%)',
        }

class ClientForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['cedula', 'nombre', 'email', 'telefono', 'direccion']
        widgets = {
            'cedula': forms.TextInput(attrs={'class': 'form-control'}),
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'cedula': "Cédula",
            'nombre': "Nombre",
            'email': "Email",
            'telefono': "Teléfono",
            'direccion': "Dirección",
        }

class MovimientoForm(forms.ModelForm):
    class Meta:
        model = Movimiento
        fields = ['concepto', 'tipo', 'monto']
        widgets = {
            'concepto': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej. Pago de servicios',
                'maxlength': 140
            }),
            'tipo': forms.Select(attrs={'class': 'form-control'}),
            'monto': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'min': '0',
                'step': '0.01'
            }),
        }


# ... (tus otros formularios) ...



# ... (tus otros formularios) ...

class CustomUserCreationForm(UserCreationForm):
    # We define the profile fields directly on the form
    cedula = forms.CharField(max_length=20, required=False, label="Cédula")
    telefono = forms.CharField(max_length=20, required=False, label="Teléfono")
    edad = forms.IntegerField(required=False, label="Edad")

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        """
        This is the key part. It runs when the form is created.
        It finds the user's profile and puts its data into the form fields.
        """
        super().__init__(*args, **kwargs)
        # Check if the form has a user instance and if that user has a profile
        if self.instance and hasattr(self.instance, 'profile'):
            profile = self.instance.profile
            # Set the initial values for the profile fields
            self.fields['cedula'].initial = profile.cedula
            self.fields['telefono'].initial = profile.telefono
            self.fields['edad'].initial = profile.edad

    def save(self, commit=True):
        """
        This part saves the data to both the User and Profile models.
        """
        # First, save the main user data
        user = super().save(commit=True)
        # Then, save the extra profile data
        profile = user.profile
        profile.cedula = self.cleaned_data.get('cedula')
        profile.telefono = self.cleaned_data.get('telefono')
        profile.edad = self.cleaned_data.get('edad')
        profile.save()
        return user