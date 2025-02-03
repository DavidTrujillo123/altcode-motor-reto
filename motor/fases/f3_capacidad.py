"""Fase 3: capacidad de pago.

ingreso computable = fijo + parte del ingreso variable
dti = (cuotas actuales + cuota del crédito pedido) / ingreso computable
puntaje = 1000 - (dti - dti_base) * pendiente_dti
"""

from decimal import Decimal

from motor.config import Config
from motor.fases.base import Fase
from motor.modelos import Contexto, Ingresos, ResultadoFase
from motor.utils.dinero import acotar, centavos, cuatro_decimales, cuota_francesa
from motor.utils.estadistica import promedio


def ingreso_variable_computable(ingresos: Ingresos, config: Config) -> Decimal:
    """Cuánto del ingreso variable de los últimos 6 meses cuenta como ingreso."""
    factor = config.decimal("capacidad.factor_ingreso_variable")
    return promedio(ingresos.variable_6m) * factor


class FaseCapacidad(Fase):
    nombre = "capacidad"

    def evaluar(self, ctx: Contexto) -> ResultadoFase:
        s = ctx.solicitud
        cfg = self.config

        ingreso = centavos(s.ingresos.fijo_mensual + ingreso_variable_computable(s.ingresos, cfg))
        cuota_nueva = cuota_francesa(s.pedido.monto, s.pedido.tasa_anual, s.pedido.plazo_meses)
        cuotas = sum((d.cuota for d in s.deudas), Decimal(0)) + cuota_nueva

        motivos = []
        if ingreso <= 0:
            dti = Decimal(9)
            motivos.append("C01_SIN_INGRESO")
        else:
            dti = cuatro_decimales(cuotas / ingreso)
        base = cfg.decimal("capacidad.dti_base")
        pendiente = cfg.decimal("capacidad.pendiente_dti")
        puntaje = centavos(acotar(1000 - (dti - base) * pendiente))
        if dti > cfg.decimal("capacidad.dti_alerta"):
            motivos.append("C02_DTI_ALTO")

        ctx.ingreso_computable = ingreso
        ctx.cuota_nueva = cuota_nueva
        ctx.dti = dti
        ctx.puntajes[self.nombre] = puntaje
        return self.resultado(
            puntaje=puntaje,
            motivos=motivos,
            detalle={"ingreso": ingreso, "cuota_nueva": cuota_nueva, "dti": dti},
        )
