from decimal import Decimal

import pytest

from motor.config import ErrorConfig, cargar


def test_produccion_hereda_de_base(produccion):
    assert produccion.entero("elegibilidad.edad_minima") == 18
    assert produccion.pesos("consumo")["buro"] == Decimal("0.40")


def test_dev_tiene_pesos_parejos(dev):
    assert dev.pesos("consumo")["capacidad"] == Decimal("0.33")


def test_perfil_inexistente():
    with pytest.raises(ErrorConfig):
        cargar("staging")


def test_falta_un_valor(produccion):
    with pytest.raises(ErrorConfig, match="no.existe"):
        produccion.valor("no.existe")
