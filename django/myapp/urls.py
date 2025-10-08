# myapp/urls.py

from django.urls import path
from . import views
from .views import MovimientoListView, MovimientoCreateView

urlpatterns = [
    # ===================================================================
    # RUTA PRINCIPAL (DASHBOARD)
    # ===================================================================
    path('', views.central, name='central'),

    # ===================================================================
    # RUTAS PARA CLIENTES
    # ===================================================================
    path('clientes/', views.client_list, name='client_list'),
    path('clientes/nuevo/', views.client_new, name='client_new'),
    path('clientes/actualizar/<int:cliente_id>/', views.client_update, name='client_update'),
    path('clientes/eliminar/<int:cliente_id>/', views.eliminar_cliente, name='eliminar_cliente'),
    path('clientes/buscar/', views.client_search, name='client_search'),

    # ===================================================================
    # RUTAS PARA PRÉSTAMOS
    # ===================================================================
    path('prestamos/', views.reservation_list, name='reservation_list'),
    path('prestamos/nuevo/', views.reservation_new, name='reservation_new'),
    path('prestamos/pendientes/', views.reservation_pending, name='reservation_pending'),
    path('prestamos/buscar/', views.reservation_search, name='reservation_search'),
    path('prestamos/actualizar/<int:prestamo_id>/', views.reservation_update, name='reservation_update'),
    path('prestamos/eliminar/<int:prestamo_id>/', views.reservation_delete, name='reservation_delete'),
    path('prestamos/<int:prestamo_id>/', views.detalle_prestamo, name='detalle_prestamo'),
    path('prestamos/<int:prestamo_id>/aprobar/', views.aprobar_prestamo, name='aprobar_prestamo'),

    # ===================================================================
    # RUTAS PARA MOVIMIENTOS (CAJA)
    # ===================================================================
    path('caja/', views.MovimientoListView.as_view(), name='movimiento_list'),
    path('caja/nuevo/', views.MovimientoCreateView.as_view(), name='movimiento_new'),
    path('caja/actualizar/<int:mov_id>/', views.movimiento_update, name='movimiento_update'),
    path('caja/eliminar/<int:mov_id>/', views.movimiento_delete, name='movimiento_delete'),
    path('caja/buscar/', views.movimiento_search, name='movimiento_search'),
    
    # ===================================================================
    # RUTAS PARA USUARIOS
    # ===================================================================
    path('usuarios/', views.user_list, name='user_list'),
    path('usuarios/nuevo/', views.user_new, name='user_new'),
    path('usuarios/actualizar/<int:user_id>/', views.user_update, name='user_update'),
    path('usuarios/eliminar/<int:user_id>/', views.user_delete, name='user_delete'),
    path('usuarios/buscar/', views.user_search, name='user_search'),

    # ===================================================================
    # RUTAS PARA API / CÁLCULOS
    # ===================================================================
    path('api/calcular-plan/', views.calcular_plan, name='calcular_plan'),
]