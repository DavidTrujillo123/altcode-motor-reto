"""Fase 5: consolidación.

Combina los puntajes de buró, capacidad y comportamiento con los pesos del perfil para el
producto pedido, y redondea el resultado (ADR-012).
"""

from decimal import Decimal

from motor.config import COMPONENTES
from motor.fases.base import Fase
from motor.modelos import Contexto, ResultadoFase
from motor.utils.redondeo import redondear_score


class FaseConsolidacion(Fase):
    nombre = "consolidacion"

    def evaluar(self, ctx: Contexto) -> ResultadoFase:
        pesos = self.config.pesos(ctx.solicitud.pedido.producto)
        faltan = [c for c in COMPONENTES if c not in ctx.puntajes]
        if faltan:
            raise RuntimeError(f"consolidación sin puntaje de: {', '.join(faltan)}")

        bruto = sum((pesos[c] * ctx.puntajes[c] for c in COMPONENTES), Decimal(0))
        ctx.score_bruto = bruto
        ctx.score_final = redondear_score(bruto)
        return self.resultado(
            puntaje=Decimal(ctx.score_final),
            detalle={"pesos": pesos, "bruto": bruto},
        )
