"""El pipeline: corre las fases en orden sobre un mismo contexto.

El orden importa: cada fase usa lo que dejaron las anteriores (capacidad deja el ingreso
computable, consolidación necesita los tres puntajes). Para agregar una fase, se escribe en
motor/fases/ y se registra acá, en su lugar.
"""

from __future__ import annotations

from decimal import localcontext

from motor.config import Config
from motor.fases.base import Fase
from motor.fases.f1_elegibilidad import FaseElegibilidad
from motor.fases.f2_buro import FaseBuro
from motor.fases.f3_capacidad import FaseCapacidad
from motor.fases.f4_comportamiento import FaseComportamiento
from motor.fases.f5_consolidacion import FaseConsolidacion
from motor.modelos import Contexto, Solicitud
from motor.utils.dinero import CONTEXTO

FASES: list[type[Fase]] = [
    FaseElegibilidad,
    FaseBuro,
    FaseCapacidad,
    FaseComportamiento,
    FaseConsolidacion,
]


def evaluar(solicitud: Solicitud, config: Config) -> Contexto:
    ctx = Contexto(solicitud=solicitud, config=config)
    with localcontext(CONTEXTO):
        for clase in FASES:
            resultado = clase(config).evaluar(ctx)
            ctx.trazas.append(resultado)
            if not resultado.aprobado:
                ctx.rechazada = True
                ctx.score_final = 0
                break
    return ctx
