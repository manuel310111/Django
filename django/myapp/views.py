from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from .forms import ClientForm, PrestamoForm,  MovimientoForm, CustomUserCreationForm
from .models import Cliente, Prestamo, Movimiento, Cuota
from .calculadoras import CalculadoraPrestamos
from django.views.decorators.http import require_POST
import json
from datetime import datetime, timedelta
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView
from django.utils import timezone
from .models import Cuota, Movimiento
from django.utils import timezone
from django.shortcuts import get_object_or_404, redirect
from django.db import models
from django.db.models import Sum
from django import forms
from django.core.paginator import Paginator
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib import messages
from django.contrib.auth.models import User
from .forms import CustomUserCreationForm
from django.db.models import Q
from .forms import CustomUserCreationForm # Asegúrate de importar este formulario



# ===================================================================
# VISTA PRINCIPAL (DASHBOARD)
# ===================================================================
def central(request):
    total_clientes = Cliente.objects.count()
    total_prestamos = Prestamo.objects.count()
    total_usuarios = User.objects.count()
    saldo_actual = Movimiento.objects.get_saldo()
    
    context = {
        'cantidad_clientes': total_clientes,
        'cantidad_prestamos': total_prestamos,
        'cantidad_usuarios': total_usuarios,
        'saldo_actual': saldo_actual,
    }
    return render(request, 'central.html', context)


# ===================================================================
# VISTAS DE CLIENTES
# ===================================================================
def client_list(request):
    clientes_list = Cliente.objects.all().order_by('nombre')
    paginator = Paginator(clientes_list, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, "client_list.html", {'page_obj': page_obj})

def client_new(request):
    if request.method == "POST":
        form = ClientForm(request.POST)
        if form.is_valid():
            cliente = form.save()
            messages.success(request, f"¡Cliente '{cliente.nombre}' guardado con éxito!")
            return redirect('client_list')
    else:
        form = ClientForm()
    return render(request, 'client_new.html', {'form': form})

def client_update(request, cliente_id):
    cliente = get_object_or_404(Cliente, id=cliente_id)
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente actualizado correctamente.')
            return redirect('client_list')
    else:
        form = ClientForm(instance=cliente)
    return render(request, 'client_update.html', {'form': form, 'cliente': cliente})

def eliminar_cliente(request, cliente_id):
    cliente = get_object_or_404(Cliente, id=cliente_id)
    cliente.delete()
    messages.success(request, "Cliente eliminado correctamente.")
    return redirect('client_list')

def client_search(request):
    query = request.GET.get('busqueda', '')
    resultados = []
    if query:
        resultados = Cliente.objects.filter(
            Q(nombre__icontains=query) | Q(cedula__icontains=query)
        ).distinct()
    context = {'query': query, 'resultados': resultados}
    return render(request, 'client_search.html', context)


# ===================================================================
# VISTAS DE PRÉSTAMOS
# ===================================================================
def reservation_list(request):
    prestamos_list = Prestamo.objects.all().order_by('-fecha_ingreso')
    paginator = Paginator(prestamos_list, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'reservation_list.html', {'page_obj': page_obj})

# In myapp/views.py

def reservation_new(request):
    # This part ONLY runs when the form is submitted (POST)
    if request.method == 'POST':
        form = PrestamoForm(request.POST)
        
        if form.is_valid():
            monto_solicitado = form.cleaned_data.get('monto')
            saldo_actual = Movimiento.objects.get_saldo()

            # The validation now happens safely inside the POST block
            if monto_solicitado > saldo_actual:
                messages.error(request, f"Saldo insuficiente. Saldo actual: ${saldo_actual:,.2f}")
                # If there's an error, we re-render the page with the form data and the error message
                context = {'form': form, 'saldo': saldo_actual}
                return render(request, 'reservation_new.html', context)
            
            # If validation passes, we save everything
            prestamo = form.save()
            
            Movimiento.objects.create(
                concepto=f"Desembolso Préstamo #{prestamo.id} a {prestamo.cliente.nombre}",
                tipo='egreso',
                monto=prestamo.monto,
                fecha=prestamo.fecha_entrega
            )
            
            cuotas_calculadas = CalculadoraPrestamos.calcular_plan(prestamo)
            for cuota_data in cuotas_calculadas:
                fecha_vencimiento = datetime.strptime(cuota_data['fecha'], '%d/%m/%Y').date()
                prestamo.cuotas.create(
                    numero_cuota=cuota_data['numero'],
                    fecha_vencimiento=fecha_vencimiento,
                    capital=cuota_data['capital'],
                    interes=cuota_data['interes'],
                    total_cuota=cuota_data['cuota'],
                    estado='pendiente'
                )

            messages.success(request, 'Préstamo creado y egreso registrado en caja.')
            return redirect('detalle_prestamo', prestamo_id=prestamo.id)

    # This part handles the initial page load (GET)
    else:
        form = PrestamoForm()

    # The context is prepared for both GET requests and invalid POST requests
    saldo_actual = Movimiento.objects.get_saldo()
    context = {'form': form, 'saldo': saldo_actual}
    return render(request, 'reservation_new.html', context)


def detalle_prestamo(request, prestamo_id):
    prestamo = get_object_or_404(Prestamo, id=prestamo_id)
    cuotas = prestamo.cuotas.all().order_by('numero_cuota')
    
    # --- Cálculos para el resumen ---
    cuotas_pendientes_qs = cuotas.filter(pagada=False)
    total_interes = cuotas.aggregate(total=Sum('interes'))['total'] or 0
    total_capital = cuotas.aggregate(total=Sum('capital'))['total'] or 0
    total_a_pagar = total_capital + total_interes
    cuotas_pendientes_count = cuotas_pendientes_qs.count()
    saldo_pendiente = cuotas_pendientes_qs.aggregate(total=Sum('total_cuota'))['total'] or 0

    context = {
        'prestamo': prestamo,
        'cuotas': cuotas,
        'hoy': timezone.now().date(), # <-- AÑADIMOS LA FECHA DE HOY
        'resumen': {
            'saldo_pendiente': saldo_pendiente,
            'total_interes': total_interes,
            'total_a_pagar': total_a_pagar,
            'cuotas_pendientes': cuotas_pendientes_count,
        }
    }
    
    return render(request, 'detalle_prestamo.html', context)

def reservation_pending(request):
    prestamos_pendientes_list = Prestamo.objects.filter(estado='pendiente').order_by('-fecha_ingreso')
    paginator = Paginator(prestamos_pendientes_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {'page_obj': page_obj}
    return render(request, 'reservation_pending.html', context)

def reservation_search(request):
    query = request.GET.get('busqueda', '')
    resultados = []
    if query:
        resultados = Prestamo.objects.filter(
            Q(id__icontains=query) | Q(cliente__nombre__icontains=query)
        ).distinct().order_by('-fecha_ingreso')
    context = {'query': query, 'resultados': resultados}
    return render(request, 'reservation_search.html', context)

def reservation_update(request, prestamo_id):
    prestamo = get_object_or_404(Prestamo, id=prestamo_id)
    if request.method == 'POST':
        form = PrestamoForm(request.POST, instance=prestamo)
        if form.is_valid():
            form.save()
            messages.success(request, 'Préstamo actualizado correctamente.')
            return redirect('reservation_list')
    else:
        form = PrestamoForm(instance=prestamo)
    return render(request, 'reservation_update.html', {'form': form, 'prestamo': prestamo})

def reservation_delete(request, prestamo_id):
    prestamo = get_object_or_404(Prestamo, id=prestamo_id)
    prestamo.delete()
    messages.success(request, 'Préstamo eliminado correctamente.')
    return redirect('reservation_list')

@require_POST
def aprobar_prestamo(request, prestamo_id):
    prestamo = get_object_or_404(Prestamo, id=prestamo_id)
    if prestamo.estado == 'pendiente':
        prestamo.estado = 'aprobado'
        prestamo.save()
        messages.success(request, f'Préstamo #{prestamo.id} aprobado.')
    return redirect('detalle_prestamo', prestamo_id=prestamo.id)


# ===================================================================
# VISTAS DE MOVIMIENTOS (CAJA)
# ===================================================================
class MovimientoListView(ListView):
    model = Movimiento
    template_name = 'movimiento_list.html'
    context_object_name = 'movimientos'
    paginate_by = 8
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['saldo'] = Movimiento.objects.get_saldo()
        return ctx

class MovimientoCreateView(CreateView):
    model = Movimiento
    form_class = MovimientoForm
    template_name = 'movimiento_new.html'
    success_url = reverse_lazy('movimiento_list')
    def form_valid(self, form):
        movimiento = form.save(commit=False)
        if movimiento.tipo == 'egreso':
            saldo_actual = Movimiento.objects.get_saldo()
            if movimiento.monto > saldo_actual:
                messages.error(self.request, f"No se puede registrar el egreso. Saldo insuficiente. Saldo actual: ${saldo_actual:,.2f}")
                return self.form_invalid(form)
        messages.success(self.request, 'Movimiento registrado correctamente.')
        return super().form_valid(form)
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['saldo'] = Movimiento.objects.get_saldo()
        return context

def movimiento_update(request, mov_id):
    movimiento = get_object_or_404(Movimiento, id=mov_id)
    if request.method == 'POST':
        form = MovimientoForm(request.POST, instance=movimiento)
        if form.is_valid():
            form.save()
            messages.success(request, 'Movimiento actualizado correctamente.')
            return redirect('movimiento_list')
    else:
        form = MovimientoForm(instance=movimiento)
    return render(request, 'movimiento_update.html', {'form': form})

def movimiento_delete(request, mov_id):
    movimiento = get_object_or_404(Movimiento, id=mov_id)
    movimiento.delete()
    messages.success(request, 'Movimiento eliminado correctamente.')
    return redirect('movimiento_list')

def movimiento_search(request):
    query = request.GET.get('busqueda', '')
    resultados = []
    if query:
        resultados = Movimiento.objects.filter(
            Q(concepto__icontains=query)
        ).order_by('-fecha')
    context = {'query': query, 'resultados': resultados}
    return render(request, 'movimiento_search.html', context)


# ===================================================================
# VISTAS DE USUARIOS
# ===================================================================
def user_list(request):
    users_list = User.objects.all().order_by('username')
    paginator = Paginator(users_list, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, "user_list.html", {'page_obj': page_obj})

def user_new(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Usuario y perfil creados correctamente.')
            return redirect('user_list')
    else:
        form = CustomUserCreationForm()
    return render(request, 'user_new.html', {'form': form})

def user_update(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Usuario actualizado correctamente.')
            return redirect('user_list')
    else:
        form = CustomUserCreationForm(instance=user)
    context = {'form': form, 'user': user}
    return render(request, 'user_update.html', context)

def user_delete(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user.delete()
    messages.success(request, 'Usuario eliminado correctamente.')
    return redirect('user_list')

def user_search(request):
    query = request.GET.get('busqueda', '')
    resultados = []
    if query:
        resultados = User.objects.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query) |
            Q(profile__cedula__icontains=query)
        ).distinct()
    context = {'query': query, 'resultados': resultados}
    return render(request, 'user_search.html', context)


# ===================================================================
# VISTAS DE API Y UTILIDADES
# ===================================================================
@require_POST
def calcular_plan(request):
    try:
        data = json.loads(request.body)
        # Aquí crearías un objeto Prestamo temporal (no guardado) para pasar a la calculadora
        # Esto evita tener que replicar la lógica de la clase simulada
        prestamo_simulado = Prestamo(**data)
        cuotas = CalculadoraPrestamos.calcular_plan(prestamo_simulado)
        return JsonResponse({'cuotas': cuotas})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)