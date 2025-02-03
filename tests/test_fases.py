from decimal import Decimal

from motor.entrada import desde_dict
from motor.fases.f1_elegibilidad import FaseElegibilidad
from motor.fases.f2_buro import FaseBuro, penalizacion_por_mora
from motor.fases.f3_capacidad import FaseCapacidad, ingreso_variable_computable
from motor.fases.f4_comportamiento import FaseComportamiento, utilizacion_tarjetas
from motor.modelos import Contexto


def ctx_de(solicitud, config):
    return Contexto(solicitud=solicitud, config=config)


def test_elegibilidad_rechaza_menores(datos, produccion):
    datos["cliente"]["edad"] = 17
    r = FaseElegibilidad(produccion).evaluar(ctx_de(desde_dict(datos), produccion))
    assert not r.aprobado and r.motivos == ["E01_EDAD"]


def test_elegibilidad_rechaza_mora_grave(datos, produccion):
    datos["buro"]["peor_mora_12m"] = 120
    r = FaseElegibilidad(produccion).evaluar(ctx_de(desde_dict(datos), produccion))
    assert "E03_MORA_GRAVE" in r.motivos


def test_buro(solicitud, produccion):
    ctx = ctx_de(solicitud, produccion)
    r = FaseBuro(produccion).evaluar(ctx)
    assert r.puntaje == Decimal("740.00") == ctx.puntajes["buro"]


def test_buro_penaliza_consultas_y_mora(datos, produccion):
    datos["buro"].update(consultas_6m=5, peor_mora_12m=30)
    r = FaseBuro(produccion).evaluar(ctx_de(desde_dict(datos), produccion))
    assert r.puntaje == Decimal("740.00") - 75 - 90
    assert r.motivos == ["B01_CONSULTAS", "B02_MORA_HISTORICA"]


def test_tramos_de_mora():
    tabla = {"0": "0", "15": "40", "30": "90", "60": "180"}
    assert penalizacion_por_mora(tabla, 0) == 0
    assert penalizacion_por_mora(tabla, 29) == 40
    assert penalizacion_por_mora(tabla, 75) == 180


def test_ingreso_variable_es_la_mitad_del_promedio(solicitud, produccion):
    # (120 + 0 + 95 + 210 + 0 + 130) / 6 * 0.5
    assert ingreso_variable_computable(solicitud.ingresos, produccion) == Decimal("46.25")


def test_capacidad(solicitud, produccion):
    ctx = ctx_de(solicitud, produccion)
    r = FaseCapacidad(produccion).evaluar(ctx)
    assert ctx.ingreso_computable == Decimal("1896.25")
    assert ctx.cuota_nueva == Decimal("246.01")
    assert ctx.dti == Decimal("0.2906")
    assert r.puntaje == Decimal("718.80")


def test_capacidad_sin_ingreso(datos, produccion):
    datos["ingresos"]["fijo_mensual"] = "0"
    datos["ingresos"]["variable_6m"] = ["0"] * 6
    r = FaseCapacidad(produccion).evaluar(ctx_de(desde_dict(datos), produccion))
    assert r.puntaje == 0 and "C01_SIN_INGRESO" in r.motivos


def test_utilizacion(solicitud):
    assert utilizacion_tarjetas(solicitud.deudas) == Decimal("0.2560")


def test_comportamiento_castiga_la_peor_mora(datos, produccion):
    datos["deudas"][1]["dias_mora"] = 30
    r = FaseComportamiento(produccion).evaluar(ctx_de(desde_dict(datos), produccion))
    assert r.puntaje == Decimal("646.40")
    assert r.motivos == ["M02_MORA_30"]
