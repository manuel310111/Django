from django.contrib import admin
from .models import Cliente, Usuario, Prestamo, Cuota

admin.site.register(Cliente)
admin.site.register(Usuario)
admin.site.register(Prestamo)
admin.site.register(Cuota)