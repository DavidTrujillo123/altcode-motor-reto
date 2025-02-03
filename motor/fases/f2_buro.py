"""Fase 2: buró de crédito.

El score del buró (300 a 900) se lleva a 0..1000 y se le restan penalizaciones por consultas
recientes y por la peor mora de los últimos 12 meses.
"""

from decimal import Decimal

from motor.fases.base import Fase
from motor.modelos import Contexto, ResultadoFase
from motor.utils.dinero import MIL, acotar, centavos


def penalizacion_por_mora(tabla: dict[str, object], dias: int) -> Decimal:
    """La penalización del tramo más alto que no supera los días de mora."""
    tramos = sorted((int(k), Decimal(str(v))) for k, v in tabla.items())
    aplicable = Decimal(0)
    for desde, puntos in tramos:
        if dias >= desde:
            aplicable = puntos
    return aplicable


class FaseBuro(Fase):
    nombre = "buro"

    def evaluar(self, ctx: Contexto) -> ResultadoFase:
        buro = ctx.solicitud.buro
        cfg = self.config
        minimo = cfg.entero("buro.score_minimo")
        maximo = cfg.entero("buro.score_maximo")

        base = Decimal(buro.score - minimo) / Decimal(maximo - minimo) * MIL
        extra = max(0, buro.consultas_6m - cfg.entero("buro.consultas_libres"))
        por_consultas = extra * cfg.decimal("buro.penalizacion_por_consulta")
        por_mora = penalizacion_por_mora(cfg.tabla("buro.penalizacion_mora"), buro.peor_mora_12m)

        puntaje = centavos(acotar(base - por_consultas - por_mora))
        ctx.puntajes[self.nombre] = puntaje
        motivos = []
        if por_consultas:
            motivos.append("B01_CONSULTAS")
        if por_mora:
            motivos.append("B02_MORA_HISTORICA")
        return self.resultado(
            puntaje=puntaje,
            motivos=motivos,
            detalle={"base": centavos(base), "consultas": por_consultas, "mora": por_mora},
        )
