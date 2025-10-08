from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

class CalculadoraPrestamos:
    @staticmethod
    def calcular_plan(prestamo):
        cuotas = []
        saldo_restante = prestamo.monto
        tasa_mensual = prestamo.tasa_interes / 100  # ← Ya se asume mensual

        # Frecuencia de pagos
        if prestamo.forma_pago == 'diario':
            dias_entre_cuotas = 1
        elif prestamo.forma_pago == 'semanal':
            dias_entre_cuotas = 7
        elif prestamo.forma_pago == 'quincenal':
            dias_entre_cuotas = 15
        else:  # mensual
            dias_entre_cuotas = 30

        # Cuota base si se paga capital + interés
        if prestamo.tipo_pago == 'capital':
            factor = (1 + tasa_mensual) ** prestamo.numero_cuotas
            cuota_base = prestamo.monto * (tasa_mensual * factor) / (factor - 1)
        else:  # Solo interés
            cuota_base = prestamo.monto * tasa_mensual

        fecha_actual = datetime.now()

        for i in range(1, prestamo.numero_cuotas + 1):
            interes = saldo_restante * tasa_mensual

            if prestamo.tipo_pago == 'capital':
                capital = cuota_base - interes
                cuota_total = cuota_base
            else:  # Solo interés
                capital = 0
                cuota_total = interes

            if i == prestamo.numero_cuotas:
                capital = saldo_restante
                cuota_total = capital + interes

            saldo_restante -= capital

            if prestamo.forma_pago == 'mensual':
                fecha_vencimiento = fecha_actual + relativedelta(months=i)
            else:
                fecha_vencimiento = fecha_actual + timedelta(days=dias_entre_cuotas * i)

            cuotas.append({
                'numero': i,
                'fecha': fecha_vencimiento.strftime('%d/%m/%Y'),
                'capital': round(capital, 2),
                'interes': round(interes, 2),
                'cuota': round(cuota_total, 2),
                'saldo_restante': round(saldo_restante, 2)
            })

        return cuotas