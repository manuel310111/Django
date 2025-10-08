# cobranza/views.py

from django.shortcuts import render, redirect, get_object_or_404
from myapp.models import Cliente, Cuota, Movimiento
from django.utils import timezone
# ¡IMPORTA EL DECORADOR!
from django.contrib.auth.decorators import login_required
from django.db.models import Sum 
# cobranza/views.py
# Asegúrate de importar tu nuevo formulario
from .forms import AbonoForm
# cobranza/views.py
# Asegúrate de importar Prestamo y tu nuevo formulario
from myapp.models import Cliente, Cuota, Movimiento, Prestamo
from .forms import AbonoForm, AbonoCapitalForm

# ... (tus otras vistas: ruta_cobranza_view, detalle_cliente_cobranza_view, etc.) ...

@login_required
def abonar_a_capital_view(request, prestamo_id):
    if request.method == 'POST':
        prestamo = get_object_or_404(Prestamo, id=prestamo_id)
        form = AbonoCapitalForm(request.POST)

        if form.is_valid():
            monto_abonado = form.cleaned_data['monto_capital']
            monto_restante_abono = monto_abonado

            # Buscamos las cuotas pendientes, de la última a la primera
            cuotas_a_pagar = prestamo.cuotas.filter(pagada=False).order_by('-numero_cuota')

            for cuota in cuotas_a_pagar:
                if monto_restante_abono <= 0:
                    break # Si ya aplicamos todo el abono, salimos del bucle
                
                saldo_de_la_cuota = cuota.saldo_cuota
                
                if monto_restante_abono >= saldo_de_la_cuota:
                    # Si el abono cubre la cuota completa, la saldamos
                    cuota.registrar_abono(saldo_de_la_cuota)
                    monto_restante_abono -= saldo_de_la_cuota
                else:
                    # Si el abono solo cubre una parte, hacemos un abono parcial
                    cuota.registrar_abono(monto_restante_abono)
                    monto_restante_abono = 0

            # Registrar el movimiento general en la caja
            Movimiento.objects.create(
                concepto=f"Abono a capital para préstamo #{prestamo.id}",
                tipo='ingreso',
                monto=monto_abonado
            )
            
            return redirect('detalle_cobro_cliente', cliente_id=prestamo.cliente.id)
    
    # Si no es POST, redirigir a la ruta principal
    return redirect('ruta_cobranza')



@login_required
def ruta_cobranza_view(request):
    # AHORA BUSCA CLIENTES CON CUALQUIER DEUDA PENDIENTE, SIN IMPORTAR LA FECHA
    clientes_con_deuda = Cliente.objects.filter(
        prestamo__cuotas__pagada=False
    ).distinct().order_by('nombre')
    
    context = {'clientes': clientes_con_deuda}
    return render(request, 'cobranza/ruta_cobranza.html', context)

# cobranza/views.py

# cobranza/views.py

@login_required
def detalle_cliente_cobranza_view(request, cliente_id):
    cliente = get_object_or_404(Cliente, id=cliente_id)
    cuotas_pendientes = Cuota.objects.filter(
        prestamo__cliente=cliente,
        pagada=False
    ).order_by('fecha_vencimiento')
    
    # Procesamiento del formulario de abono
    if request.method == 'POST':
        form = AbonoForm(request.POST)
        if form.is_valid():
            monto_abonado = form.cleaned_data['monto']
            # El ID de la cuota a la que se abona vendrá del formulario
            cuota_id = request.POST.get('cuota_id')
            cuota = get_object_or_404(Cuota, id=cuota_id)
            
            # Usamos el método que creamos en el modelo
            cuota.registrar_abono(monto_abonado)
            
            # Registramos el movimiento en la caja
            Movimiento.objects.create(
                concepto=f"Abono a cuota #{cuota.numero_cuota} de {cliente.nombre}",
                tipo='ingreso',
                monto=monto_abonado
            )
            # Redirigimos a la misma página para ver el resultado
            return redirect('detalle_cobro_cliente', cliente_id=cliente.id)
    else:
        form = AbonoForm()

    saldo_total_pendiente = cuotas_pendientes.aggregate(total=Sum('total_cuota'))['total'] or 0
    # Restamos lo que ya se ha pagado de esas cuotas
    total_pagado = cuotas_pendientes.aggregate(total=Sum('monto_pagado'))['total'] or 0
    saldo_total_pendiente -= total_pagado

    context = {
        'cliente': cliente,
        'cuotas_pendientes': cuotas_pendientes,
        'saldo_total_pendiente': saldo_total_pendiente,
        'form_abono': AbonoForm(), # Formulario para abono parcial
        'form_abono_capital': AbonoCapitalForm(), # <-- AÑADE ESTO
     }   
    return render(request, 'cobranza/detalle_cobro_cliente.html', context)

@login_required # <-- AÑADE ESTA LÍNEA
def registrar_pago_view(request, cuota_id):
    # ... (el resto del código de la vista no cambia)
    if request.method == 'POST':
        cuota = get_object_or_404(Cuota, id=cuota_id)
        cuota.pagada = True
        cuota.estado = 'pagada'
        cuota.fecha_pago = timezone.now().date()
        cuota.save()
        Movimiento.objects.create(concepto=f"Pago cuota #{cuota.numero_cuota} de {cuota.prestamo.cliente.nombre}", tipo='ingreso', monto=cuota.total_cuota)
        return redirect('detalle_cobro_cliente', cliente_id=cuota.prestamo.cliente.id)
    return redirect('ruta_cobranza')

hoy = timezone.now().date() # Obtenemos la fecha de hoy (25 de Septiembre)

clientes_con_deuda = Cliente.objects.filter(
    prestamo__cuotas__pagada=False,
    prestamo__cuotas__fecha_vencimiento=hoy # <-- La lógica clave está aquí
).distinct()