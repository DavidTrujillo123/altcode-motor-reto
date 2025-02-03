"""Modelos del motor: la solicitud que entra y el contexto que recorre las fases."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from motor.config import Config

TIPOS_EMPLEO = ("dependiente", "independiente")
TIPOS_DEUDA = ("tarjeta", "consumo", "automotriz", "hipotecario")
PRODUCTOS = ("consumo", "automotriz")


@dataclass(frozen=True)
class Cliente:
    edad: int
    tipo_empleo: str
    antiguedad_laboral_meses: int


@dataclass(frozen=True)
class Ingresos:
    fijo_mensual: Decimal
    variable_6m: tuple[Decimal, ...]  # del mes más antiguo al más reciente


@dataclass(frozen=True)
class Deuda:
    tipo: str
    saldo: Decimal
    cuota: Decimal
    dias_mora: int
    cupo: Decimal | None = None  # solo tarjetas

    @property
    def es_tarjeta(self) -> bool:
        return self.tipo == "tarjeta"


@dataclass(frozen=True)
class Buro:
    score: int
    consultas_6m: int
    peor_mora_12m: int


@dataclass(frozen=True)
class Pedido:
    producto: str
    monto: Decimal
    plazo_meses: int
    tasa_anual: Decimal


@dataclass(frozen=True)
class Solicitud:
    solicitud_id: str
    cliente: Cliente
    ingresos: Ingresos
    deudas: tuple[Deuda, ...]
    buro: Buro
    pedido: Pedido


@dataclass
class ResultadoFase:
    """Lo que deja cada fase: su puntaje (0 a 1000) o el rechazo, y por qué."""

    fase: str
    puntaje: Decimal | None = None
    aprobado: bool = True
    motivos: list[str] = field(default_factory=list)
    detalle: dict[str, Any] = field(default_factory=dict)


@dataclass
class Contexto:
    """Estado compartido entre fases. Cada fase lee lo que dejaron las anteriores.

    No usa slots a propósito: una fase puede dejar datos propios para las siguientes.
    """

    solicitud: Solicitud
    config: Config
    puntajes: dict[str, Decimal] = field(default_factory=dict)
    trazas: list[ResultadoFase] = field(default_factory=list)
    ingreso_computable: Decimal | None = None
    cuota_nueva: Decimal | None = None
    dti: Decimal | None = None
    rechazada: bool = False
    score_bruto: Decimal | None = None
    score_final: int | None = None

    @property
    def motivos(self) -> list[str]:
        return [m for t in self.trazas for m in t.motivos]
