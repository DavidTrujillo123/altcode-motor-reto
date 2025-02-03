"""Fase 4: comportamiento de pago con las deudas actuales.

Castiga la utilización alta de tarjetas y la mora vigente.
"""

from decimal import Decimal

from motor.fases.base import Fase
from motor.modelos import Contexto, Deuda, ResultadoFase
from motor.utils.dinero import acotar, centavos, cuatro_decimales
from motor.utils.estadistica import maximo


def utilizacion_tarjetas(deudas: tuple[Deuda, ...]) -> Decimal:
    tarjetas = [d for d in deudas if d.es_tarjeta and d.cupo]
    cupo = sum((d.cupo for d in tarjetas if d.cupo), Decimal(0))
    if not cupo:
        return Decimal(0)
    return cuatro_decimales(sum((d.saldo for d in tarjetas), Decimal(0)) / cupo)


class FaseComportamiento(Fase):
    nombre = "comportamiento"

    def evaluar(self, ctx: Contexto) -> ResultadoFase:
        deudas = ctx.solicitud.deudas
        cfg = self.config

        utilizacion = utilizacion_tarjetas(deudas)
        puntaje = 1000 - utilizacion * cfg.decimal("comportamiento.peso_utilizacion")

        motivos = []
        peor = maximo([d.dias_mora for d in deudas])
        if peor >= 30:
            puntaje -= cfg.decimal("comportamiento.penalizacion_mora_30")
            motivos.append("M02_MORA_30")
        elif peor >= 15:
            puntaje -= cfg.decimal("comportamiento.penalizacion_mora_15")
            motivos.append("M01_MORA_15")
        if utilizacion > cfg.decimal("comportamiento.utilizacion_alerta"):
            motivos.append("M03_UTILIZACION_ALTA")

        puntaje = centavos(acotar(puntaje))
        ctx.puntajes[self.nombre] = puntaje
        return self.resultado(
            puntaje=puntaje,
            motivos=motivos,
            detalle={"utilizacion": utilizacion, "peor_mora": peor},
        )
