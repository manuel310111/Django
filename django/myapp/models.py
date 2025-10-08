from django.db import models
from django.utils import timezone
from django.db.models import Sum
from django.contrib.auth.models import User # Importamos el modelo User
from django.db.models.signals import post_save # Importamos los signals
from django.dispatch import receiver # Importamos el decorador receiver

# myapp/models.py



class MovimientoManager(models.Manager):
    def get_saldo(self):
        tot_ing = self.filter(tipo='ingreso').aggregate(s=Sum('monto'))['s'] or 0
        tot_egr = self.filter(tipo='egreso').aggregate(s=Sum('monto'))['s'] or 0
        return tot_ing - tot_egr

class Movimiento(models.Model):
    TIPO_CHOICES = [
        ('ingreso', 'Ingreso'),
        ('egreso', 'Egreso'),
    ]
    objects = MovimientoManager()
    concepto = models.CharField(max_length=200)
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES)
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    fecha = models.DateField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.concepto} - {self.monto}"

    @classmethod
    def get_saldo(cls):
        ingresos = cls.objects.filter(tipo='ingreso').aggregate(Sum('monto'))['monto__sum'] or 0
        egresos = cls.objects.filter(tipo='egreso').aggregate(Sum('monto'))['monto__sum'] or 0
        return ingresos - egresos

created_at = models.DateTimeField(auto_now_add=True)
# models.py

class Cliente(models.Model):
    cedula = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=200)
    email = models.EmailField(max_length=200)
    telefono = models.CharField(max_length=20)
    direccion = models.TextField()


    def __str__(self):
        return f"{self.nombre}"

class Prestamo(models.Model):
    ESTADO_CHOICES = [
        ('aprobado', 'Aprobado'),
        ('pendiente', 'Pendiente'),
        ('denegado', 'Denegado'),
    ]
    FORMA_PAGO_CHOICES = [
        ('diario', 'Diario'),
        ('semanal', 'Semanal'),
        ('quincenal', 'Quincenal'),
        ('mensual', 'Mensual'),
    ]
    TIPO_PAGO_CHOICES = [
    ('interes', 'Solo Interés'),
    ('capital', 'Capital + Interés'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, null=True)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='pendiente')
    fecha_ingreso = models.DateField(auto_now_add=True)
    fecha_entrega = models.DateField(default=timezone.now)
    tasa_interes = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    forma_pago = models.CharField(max_length=20, choices=FORMA_PAGO_CHOICES)
    tipo_pago = models.CharField(max_length=20, choices=TIPO_PAGO_CHOICES, default='capital')
    numero_cuotas = models.PositiveIntegerField(default=1)
    interes_mora = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    monto = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)

    @property
    def cuotas_pagadas(self):
        return self.cuotas.filter(pagada=True).count()  # Cambiado de cuota_set a cuotas

    def _str_(self):
        return f"Préstamo #{self.id} - {self.cliente}"

class Cuota(models.Model):
    # ... (los campos existentes como prestamo, numero_cuota, etc. no cambian) ...
    prestamo = models.ForeignKey('Prestamo', on_delete=models.CASCADE, related_name='cuotas')
    numero_cuota = models.PositiveIntegerField()
    fecha_vencimiento = models.DateField()
    capital = models.DecimalField(max_digits=10, decimal_places=2)
    interes = models.DecimalField(max_digits=10, decimal_places=2)
    total_cuota = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # --- NUEVOS CAMPOS Y CAMBIOS ---
    monto_pagado = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    pagada = models.BooleanField(default=False) # Este campo ahora lo actualizaremos automáticamente
    fecha_pago = models.DateField(null=True, blank=True)
    estado = models.CharField(max_length=20, default='pendiente')

    @property
    def saldo_cuota(self):
        """Calcula cuánto falta por pagar de esta cuota."""
        return self.total_cuota - self.monto_pagado

    def registrar_abono(self, monto):
        """Añade un pago a esta cuota y actualiza su estado."""
        self.monto_pagado += monto
        if self.saldo_cuota <= 0:
            self.pagada = True
            self.estado = 'pagada'
            self.fecha_pago = timezone.now().date()
        self.save()

    class Meta:
        ordering = ['numero_cuota']

    def __str__(self):
        return f"Cuota {self.numero_cuota} - Préstamo #{self.prestamo.id}"
    
class Usuario(models.Model):
    nombre = models.CharField(max_length=255)
    # Agrega otros campos necesarios
    
    def _str_(self):
        return self.nombre
    

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE) # La relación uno-a-uno
    cedula = models.CharField(max_length=20, blank=True)
    telefono = models.CharField(max_length=20, blank=True)
    edad = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return self.user.username

# ESTAS FUNCIONES CREAN UN PERFIL AUTOMÁTICAMENTE CUANDO SE CREA UN USUARIO
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()