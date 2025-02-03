from decimal import Decimal

import pytest

from motor.utils.dinero import MontoInvalido, a_decimal, acotar, centavos, cuota_francesa


def test_a_decimal_no_pasa_por_float():
    assert a_decimal("0.1") + a_decimal("0.2") == Decimal("0.3")
    assert a_decimal(3) == Decimal(3)


@pytest.mark.parametrize("valor", [True, None, "abc", "NaN", [1]])
def test_a_decimal_rechaza_basura(valor):
    with pytest.raises(MontoInvalido):
        a_decimal(valor)


def test_centavos_redondea_mitad_hacia_arriba():
    assert centavos(Decimal("2.345")) == Decimal("2.35")
    assert centavos(Decimal("2.344")) == Decimal("2.34")


def test_acotar():
    assert acotar(Decimal(-5)) == 0
    assert acotar(Decimal(1200)) == 1000


def test_cuota_francesa():
    assert cuota_francesa(Decimal("5000"), Decimal("0.1650"), 24) == Decimal("246.01")
    assert cuota_francesa(Decimal("1200"), Decimal("0"), 12) == Decimal("100.00")
