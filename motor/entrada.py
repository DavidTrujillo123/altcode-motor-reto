"""Lectura y validación de la solicitud (JSON).

Sin librerías de validación: los mensajes de error tienen que ser claros para el equipo de
Riesgo, que arma los casos a mano.
"""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path
from typing import Any

from motor.modelos import (
    PRODUCTOS,
    TIPOS_DEUDA,
    TIPOS_EMPLEO,
    Buro,
    Cliente,
    Deuda,
    Ingresos,
    Pedido,
    Solicitud,
)
from motor.utils.dinero import MontoInvalido, a_decimal

MESES_VARIABLE = 6


class ErrorEntrada(ValueError):
    def __init__(self, problemas: list[str]) -> None:
        super().__init__("; ".join(problemas))
        self.problemas = problemas


class _Lector:
    def __init__(self) -> None:
        self.problemas: list[str] = []

    def tabla(self, datos: Any, campo: str) -> dict[str, Any]:
        valor = datos.get(campo) if isinstance(datos, dict) else None
        if not isinstance(valor, dict):
            self.problemas.append(f"{campo}: falta o no es un objeto")
            return {}
        return valor

    def entero(self, datos: dict[str, Any], campo: str, minimo: int, maximo: int) -> int:
        valor = datos.get(campo)
        if not isinstance(valor, int) or isinstance(valor, bool):
            self.problemas.append(f"{campo}: tiene que ser un entero")
            return minimo
        if not minimo <= valor <= maximo:
            self.problemas.append(f"{campo}: {valor} fuera de rango ({minimo} a {maximo})")
        return valor

    def monto(self, datos: dict[str, Any], campo: str, minimo: Decimal = Decimal(0)) -> Decimal:
        try:
            valor = a_decimal(datos.get(campo), campo)
        except MontoInvalido as exc:
            self.problemas.append(str(exc))
            return Decimal(0)
        if valor < minimo:
            self.problemas.append(f"{campo}: no puede ser menor que {minimo}")
        return valor

    def opcion(self, datos: dict[str, Any], campo: str, opciones: tuple[str, ...]) -> str:
        valor = datos.get(campo)
        if valor not in opciones:
            self.problemas.append(f"{campo}: {valor!r} no es una de {', '.join(opciones)}")
            return opciones[0]
        return valor


def desde_dict(datos: Any) -> Solicitud:
    lector = _Lector()
    if not isinstance(datos, dict):
        raise ErrorEntrada(["la solicitud tiene que ser un objeto JSON"])

    solicitud_id = datos.get("solicitud_id")
    if not isinstance(solicitud_id, str) or not solicitud_id.strip():
        lector.problemas.append("solicitud_id: falta")
        solicitud_id = "SIN-ID"

    c = lector.tabla(datos, "cliente")
    cliente = Cliente(
        edad=lector.entero(c, "edad", 0, 120),
        tipo_empleo=lector.opcion(c, "tipo_empleo", TIPOS_EMPLEO),
        antiguedad_laboral_meses=lector.entero(c, "antiguedad_laboral_meses", 0, 600),
    )

    i = lector.tabla(datos, "ingresos")
    variable = i.get("variable_6m")
    if not isinstance(variable, list) or len(variable) != MESES_VARIABLE:
        lector.problemas.append(f"variable_6m: tiene que ser una lista de {MESES_VARIABLE} montos")
        variable = ["0"] * MESES_VARIABLE
    meses = []
    for n, v in enumerate(variable, start=1):
        try:
            monto = a_decimal(v, f"variable_6m[{n}]")
        except MontoInvalido as exc:
            lector.problemas.append(str(exc))
            monto = Decimal(0)
        if monto < 0:
            lector.problemas.append(f"variable_6m[{n}]: no puede ser negativo")
        meses.append(monto)
    ingresos = Ingresos(fijo_mensual=lector.monto(i, "fijo_mensual"), variable_6m=tuple(meses))

    deudas = []
    crudas = datos.get("deudas", [])
    if not isinstance(crudas, list):
        lector.problemas.append("deudas: tiene que ser una lista")
        crudas = []
    for n, d in enumerate(crudas, start=1):
        if not isinstance(d, dict):
            lector.problemas.append(f"deudas[{n}]: no es un objeto")
            continue
        tipo = lector.opcion(d, "tipo", TIPOS_DEUDA)
        cupo = lector.monto(d, "cupo") if tipo == "tarjeta" else None
        if tipo == "tarjeta" and cupo is not None and cupo <= 0:
            lector.problemas.append(f"deudas[{n}].cupo: una tarjeta necesita cupo")
        deudas.append(
            Deuda(
                tipo=tipo,
                saldo=lector.monto(d, "saldo"),
                cuota=lector.monto(d, "cuota"),
                dias_mora=lector.entero(d, "dias_mora", 0, 720),
                cupo=cupo,
            )
        )

    b = lector.tabla(datos, "buro")
    buro = Buro(
        score=lector.entero(b, "score", 300, 900),
        consultas_6m=lector.entero(b, "consultas_6m", 0, 99),
        peor_mora_12m=lector.entero(b, "peor_mora_12m", 0, 720),
    )

    s = lector.tabla(datos, "solicitud")
    pedido = Pedido(
        producto=lector.opcion(s, "producto", PRODUCTOS),
        monto=lector.monto(s, "monto", Decimal("100")),
        plazo_meses=lector.entero(s, "plazo_meses", 1, 120),
        tasa_anual=lector.monto(s, "tasa_anual"),
    )

    if lector.problemas:
        raise ErrorEntrada(lector.problemas)
    return Solicitud(
        solicitud_id=solicitud_id.strip(),
        cliente=cliente,
        ingresos=ingresos,
        deudas=tuple(deudas),
        buro=buro,
        pedido=pedido,
    )


def leer(ruta: str | Path) -> Solicitud:
    try:
        texto = Path(ruta).read_text("utf-8")
    except OSError as exc:
        raise ErrorEntrada([f"no se pudo leer {ruta}: {exc.strerror}"]) from None
    try:
        datos = json.loads(texto, parse_float=Decimal)
    except json.JSONDecodeError as exc:
        raise ErrorEntrada([f"{ruta}: JSON inválido (línea {exc.lineno}): {exc.msg}"]) from None
    return desde_dict(datos)
