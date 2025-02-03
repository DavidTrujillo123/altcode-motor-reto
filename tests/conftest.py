import copy
import json
from pathlib import Path

import pytest

from motor.config import cargar
from motor.entrada import desde_dict

EJEMPLO = Path(__file__).resolve().parent.parent / "ejemplos" / "solicitud-ejemplo.json"


@pytest.fixture
def datos():
    """La solicitud de ejemplo como dict, para modificarla en cada test."""
    return copy.deepcopy(json.loads(EJEMPLO.read_text("utf-8")))


@pytest.fixture
def solicitud(datos):
    return desde_dict(datos)


@pytest.fixture
def produccion():
    return cargar("produccion")


@pytest.fixture
def dev():
    return cargar("dev")
