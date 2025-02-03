"""Evaluación en lote: todas las solicitudes de una carpeta, con un resumen en CSV.

Lo usa Riesgo para comparar perfiles antes de aprobar un cambio de pesos.
"""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from pathlib import Path

from motor.auditoria import huella
from motor.config import Config
from motor.entrada import ErrorEntrada, leer
from motor.pipeline import evaluar

COLUMNAS = ("archivo", "solicitud_id", "score", "rechazada", "motivos", "huella", "error")


@dataclass
class Fila:
    archivo: str
    solicitud_id: str = ""
    score: int | None = None
    rechazada: bool = False
    motivos: str = ""
    huella: str = ""
    error: str = ""


def evaluar_carpeta(carpeta: Path, config: Config) -> list[Fila]:
    filas = []
    for ruta in sorted(carpeta.glob("*.json")):
        fila = Fila(archivo=ruta.name)
        try:
            solicitud = leer(ruta)
        except ErrorEntrada as exc:
            fila.error = "; ".join(exc.problemas)
            filas.append(fila)
            continue
        ctx = evaluar(solicitud, config)
        fila.solicitud_id = solicitud.solicitud_id
        fila.score = ctx.score_final
        fila.rechazada = ctx.rechazada
        fila.motivos = " ".join(dict.fromkeys(ctx.motivos))
        fila.huella = huella(solicitud, config)
        filas.append(fila)
    return filas


def como_csv(filas: list[Fila]) -> str:
    salida = io.StringIO()
    escritor = csv.writer(salida, lineterminator="\n")
    escritor.writerow(COLUMNAS)
    for f in filas:
        escritor.writerow(
            [f.archivo, f.solicitud_id, "" if f.score is None else f.score, f.rechazada, f.motivos, f.huella, f.error]
        )
    return salida.getvalue()


def resumen(filas: list[Fila]) -> str:
    validas = [f for f in filas if not f.error]
    aprobadas = [f for f in validas if not f.rechazada]
    promedio = sum(f.score or 0 for f in aprobadas) / len(aprobadas) if aprobadas else 0
    return (
        f"{len(filas)} solicitudes · {len(filas) - len(validas)} con error · "
        f"{len(validas) - len(aprobadas)} rechazadas · score promedio {promedio:.1f}"
    )
