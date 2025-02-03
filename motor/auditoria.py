"""Huella de cada evaluación, para auditoría.

Cumplimiento pide poder reproducir cualquier score: guardamos un hash de la solicitud, del
perfil usado y de la versión del motor. Dos evaluaciones con la misma huella tienen que dar
el mismo score.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict
from decimal import Decimal
from typing import Any

from motor import __version__
from motor.config import Config
from motor.modelos import Solicitud


def _normal(valor: Any) -> Any:
    if isinstance(valor, Decimal):
        return format(valor.normalize(), "f")
    if isinstance(valor, dict):
        return {k: _normal(v) for k, v in sorted(valor.items())}
    if isinstance(valor, (list, tuple)):
        return [_normal(v) for v in valor]
    return valor


def huella(solicitud: Solicitud, config: Config) -> str:
    contenido = {
        "motor": __version__,
        "perfil": config.perfil,
        "config": _normal(config.datos),
        "solicitud": _normal(asdict(solicitud)),
    }
    texto = json.dumps(contenido, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:16]
