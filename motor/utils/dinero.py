"""Montos y tasas con Decimal.

Todo el motor trabaja con Decimal: un float no representa bien los centavos y el score tiene que
salir idéntico en cualquier máquina. Los valores intermedios se cuantizan en puntos fijos (ver
docs/FASES.md) para que el resultado no dependa del orden de las operaciones.
"""

from decimal import ROUND_HALF_UP, Context, Decimal, InvalidOperation

# Contexto con el que corre el pipeline (ver motor.pipeline).
CONTEXTO = Context(prec=28, rounding=ROUND_HALF_UP)

CENTAVO = Decimal("0.01")
DIEZMILESIMA = Decimal("0.0001")
CERO = Decimal(0)
MIL = Decimal(1000)


class MontoInvalido(ValueError):
    pass


def a_decimal(valor: object, campo: str = "valor") -> Decimal:
    """Convierte texto o número a Decimal sin pasar por float."""
    if isinstance(valor, bool):
        raise MontoInvalido(f"{campo}: se esperaba un número, llegó {valor!r}")
    if isinstance(valor, Decimal):
        return valor
    if isinstance(valor, int):
        return Decimal(valor)
    if isinstance(valor, float):
        return Decimal(repr(valor))
    if isinstance(valor, str):
        try:
            resultado = Decimal(valor.strip())
        except InvalidOperation:
            raise MontoInvalido(f"{campo}: {valor!r} no es un número") from None
        if not resultado.is_finite():
            raise MontoInvalido(f"{campo}: {valor!r} no es un número finito")
        return resultado
    raise MontoInvalido(f"{campo}: se esperaba un número, llegó {type(valor).__name__}")


def centavos(valor: Decimal) -> Decimal:
    """Redondea a centavos (mitad hacia arriba, como el core bancario)."""
    return valor.quantize(CENTAVO, rounding=ROUND_HALF_UP)


def cuatro_decimales(valor: Decimal) -> Decimal:
    return valor.quantize(DIEZMILESIMA, rounding=ROUND_HALF_UP)


def acotar(valor: Decimal, minimo: Decimal = CERO, maximo: Decimal = MIL) -> Decimal:
    return max(minimo, min(maximo, valor))


def cuota_francesa(monto: Decimal, tasa_anual: Decimal, plazo_meses: int) -> Decimal:
    """Cuota fija mensual (sistema francés), en centavos.

    Con tasa 0 la cuota es monto / plazo.
    """
    if plazo_meses <= 0:
        raise MontoInvalido("plazo_meses: tiene que ser mayor que 0")
    if monto <= 0:
        return CERO
    tasa = tasa_anual / 12
    if tasa == 0:
        return centavos(monto / plazo_meses)
    factor = (1 + tasa) ** (-plazo_meses)
    return centavos(monto * tasa / (1 - factor))
