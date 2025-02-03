"""Redondeo del score final.

ADR-012: el score se redondea al entero más cercano, con las mitades hacia arriba (igual que
el reporte regulatorio). Ver docs/adr/ADR-012-redondeo.md.
"""

from decimal import ROUND_HALF_UP, Decimal


def redondear_score(valor: Decimal) -> int:
    return int(valor.quantize(Decimal(1), rounding=ROUND_HALF_UP))
