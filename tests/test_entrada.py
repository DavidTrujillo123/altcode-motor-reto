import pytest

from motor.entrada import ErrorEntrada, desde_dict


def test_lee_la_solicitud_de_ejemplo(solicitud):
    assert solicitud.solicitud_id == "SOL-00001"
    assert len(solicitud.ingresos.variable_6m) == 6
    assert solicitud.deudas[0].es_tarjeta


def test_junta_todos_los_problemas(datos):
    datos["cliente"]["edad"] = "cuarenta"
    datos["ingresos"]["variable_6m"] = ["1", "2"]
    datos["solicitud"]["producto"] = "hipoteca"
    with pytest.raises(ErrorEntrada) as exc:
        desde_dict(datos)
    assert len(exc.value.problemas) == 3


def test_tarjeta_sin_cupo(datos):
    datos["deudas"][0]["cupo"] = "0"
    with pytest.raises(ErrorEntrada, match="cupo"):
        desde_dict(datos)
