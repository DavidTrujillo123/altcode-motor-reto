"""Contrato de una fase.

Una fase recibe el contexto, lee lo que necesite de la solicitud, de la configuración y de las
fases anteriores, y devuelve un ResultadoFase. Si `aprobado` es False el pipeline corta y la
solicitud queda rechazada (score 0).
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from motor.config import Config
from motor.modelos import Contexto, ResultadoFase


class Fase(ABC):
    #: Nombre corto, usado en trazas, reportes y como clave en `ctx.puntajes`.
    nombre: str = ""

    def __init__(self, config: Config) -> None:
        self.config = config

    @abstractmethod
    def evaluar(self, ctx: Contexto) -> ResultadoFase: ...

    def resultado(self, **kwargs: object) -> ResultadoFase:
        return ResultadoFase(fase=self.nombre, **kwargs)  # type: ignore[arg-type]

    def __repr__(self) -> str:
        return f"<{type(self).__name__} {self.nombre}>"
