"""Salida del motor: texto para personas, JSON para integraciones."""

from __future__ import annotations

import json
from decimal import Decimal
from typing import Any

from motor import __version__
from motor.auditoria import huella
from motor.explicacion import explicar
from motor.modelos import Contexto


def _plano(valor: Any) -> Any:
    if isinstance(valor, Decimal):
        return str(valor)
    if isinstance(valor, dict):
        return {k: _plano(v) for k, v in valor.items()}
    if isinstance(valor, (list, tuple)):
        return [_plano(v) for v in valor]
    return valor


def como_dict(ctx: Contexto) -> dict[str, Any]:
    return {
        "solicitud_id": ctx.solicitud.solicitud_id,
        "perfil": ctx.config.perfil,
        "version": __version__,
        "huella": huella(ctx.solicitud, ctx.config),
        "rechazada": ctx.rechazada,
        "score": ctx.score_final,
        "score_bruto": _plano(ctx.score_bruto),
        "fases": [
            {
                "fase": t.fase,
                "aprobado": t.aprobado,
                "puntaje": _plano(t.puntaje),
                "motivos": t.motivos,
                "detalle": _plano(t.detalle),
            }
            for t in ctx.trazas
        ],
    }


def como_json(ctx: Contexto) -> str:
    return json.dumps(como_dict(ctx), ensure_ascii=False, indent=2)


def como_texto(ctx: Contexto, detallado: bool = False) -> str:
    lineas = [
        f"Solicitud {ctx.solicitud.solicitud_id} · perfil {ctx.config.perfil} · motor {__version__}"
    ]
    for t in ctx.trazas:
        if t.puntaje is None:
            estado = "aprobada" if t.aprobado else "RECHAZADA"
        else:
            estado = str(t.puntaje)
        lineas.append(f"  {t.fase:<20}{estado}")
        if detallado:
            for clave, valor in t.detalle.items():
                lineas.append(f"      {clave}: {_plano(valor)}")
    if ctx.score_bruto is not None:
        lineas.append(f"  {'score bruto':<20}{ctx.score_bruto}")
    lineas.append(f"Score final: {ctx.score_final}")
    motivos = explicar(ctx.motivos)
    if motivos:
        lineas.append("Motivos:")
        lineas += [f"  - {m}" for m in motivos]
    return "\n".join(lineas)
