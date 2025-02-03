"""Configuración por perfiles (TOML).

Cada perfil vive en config/<perfil>.toml y puede heredar de otro con `hereda = "base"`. Las
tablas se mezclan en profundidad: el perfil solo declara lo que cambia. Los números con
decimales van entre comillas para no pasar por float.
"""

from __future__ import annotations

import os
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any

from motor.utils.dinero import a_decimal

CARPETA = Path(__file__).resolve().parent.parent / "config"
PERFIL_POR_DEFECTO = os.environ.get("MOTOR_PERFIL", "dev")
COMPONENTES = ("buro", "capacidad", "comportamiento")


class ErrorConfig(Exception):
    pass


def _mezclar(base: Mapping[str, Any], encima: Mapping[str, Any]) -> dict[str, Any]:
    resultado = dict(base)
    for clave, valor in encima.items():
        if isinstance(valor, Mapping) and isinstance(resultado.get(clave), Mapping):
            resultado[clave] = _mezclar(resultado[clave], valor)
        else:
            resultado[clave] = valor
    return resultado


def _leer(perfil: str, carpeta: Path, vistos: tuple[str, ...] = ()) -> dict[str, Any]:
    if perfil in vistos:
        raise ErrorConfig(f"herencia circular: {' -> '.join((*vistos, perfil))}")
    ruta = carpeta / f"{perfil}.toml"
    if not ruta.is_file():
        raise ErrorConfig(f"no existe el perfil '{perfil}' ({ruta})")
    with ruta.open("rb") as f:
        datos = tomllib.load(f)
    padre = datos.pop("hereda", None)
    if padre is None:
        return datos
    return _mezclar(_leer(padre, carpeta, (*vistos, perfil)), datos)


@dataclass(frozen=True)
class Config:
    perfil: str
    datos: dict[str, Any]

    def valor(self, ruta: str) -> Any:
        actual: Any = self.datos
        for parte in ruta.split("."):
            if not isinstance(actual, Mapping) or parte not in actual:
                raise ErrorConfig(f"falta '{ruta}' en el perfil '{self.perfil}'")
            actual = actual[parte]
        return actual

    def decimal(self, ruta: str) -> Decimal:
        return a_decimal(self.valor(ruta), ruta)

    def entero(self, ruta: str) -> int:
        valor = self.valor(ruta)
        if not isinstance(valor, int) or isinstance(valor, bool):
            raise ErrorConfig(f"'{ruta}' tiene que ser un entero")
        return valor

    def tabla(self, ruta: str) -> dict[str, Any]:
        valor = self.valor(ruta)
        if not isinstance(valor, Mapping):
            raise ErrorConfig(f"'{ruta}' tiene que ser una tabla")
        return dict(valor)

    def pesos(self, producto: str) -> dict[str, Decimal]:
        """Peso de cada componente en la consolidación. Tienen que sumar 1."""
        tabla = self.tabla(f"pesos.{producto}")
        pesos = {c: a_decimal(tabla.get(c, "0"), f"pesos.{producto}.{c}") for c in COMPONENTES}
        if sum(pesos.values()) != 1:
            raise ErrorConfig(f"los pesos de '{producto}' suman {sum(pesos.values())}, no 1")
        return pesos


def cargar(perfil: str | None = None, carpeta: Path = CARPETA) -> Config:
    nombre = perfil or PERFIL_POR_DEFECTO
    return Config(perfil=nombre, datos=_leer(nombre, carpeta))
