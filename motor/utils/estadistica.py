"""Estadística mínima sobre Decimal (statistics funciona, pero queremos errores claros)."""

from collections.abc import Sequence
from decimal import Decimal


def promedio(valores: Sequence[Decimal]) -> Decimal:
    if not valores:
        raise ValueError("promedio de una lista vacía")
    return sum(valores, Decimal(0)) / len(valores)


def meses_con_ingreso(valores: Sequence[Decimal]) -> int:
    """Cuántos meses tuvieron ingreso mayor que cero."""
    return sum(1 for v in valores if v > 0)


def maximo(valores: Sequence[int], defecto: int = 0) -> int:
    return max(valores, default=defecto)
