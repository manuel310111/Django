# cobranza/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # 1. La página principal del cobrador (su ruta)
    path('', views.ruta_cobranza_view, name='ruta_cobranza'),

    # 2. La página para ver las deudas de un cliente específico
    path('cliente/<int:cliente_id>/', views.detalle_cliente_cobranza_view, name='detalle_cobro_cliente'),

    # 3. La acción para registrar el pago de una cuota
    path('registrar_pago/<int:cuota_id>/', views.registrar_pago_view, name='registrar_pago'),

    path('prestamo/<int:prestamo_id>/abonar_capital/', views.abonar_a_capital_view, name='abonar_a_capital'),
]