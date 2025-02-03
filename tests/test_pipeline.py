from decimal import Decimal

from motor.entrada import desde_dict
from motor.pipeline import FASES, evaluar
from motor.utils.redondeo import redondear_score


def test_orden_de_las_fases():
    assert [f.nombre for f in FASES] == [
        "elegibilidad",
        "buro",
        "capacidad",
        "comportamiento",
        "consolidacion",
    ]


def test_score_en_produccion(solicitud, produccion):
    ctx = evaluar(solicitud, produccion)
    assert ctx.score_bruto == Decimal("759.1800")
    assert ctx.score_final == 759


def test_el_perfil_cambia_el_score(solicitud, dev):
    assert evaluar(solicitud, dev).score_final == 768


def test_rechazo_corta_el_pipeline(datos, produccion):
    datos["cliente"]["antiguedad_laboral_meses"] = 2
    ctx = evaluar(desde_dict(datos), produccion)
    assert ctx.rechazada and ctx.score_final == 0
    assert [t.fase for t in ctx.trazas] == ["elegibilidad"]


def test_redondeo_mitad_hacia_arriba():
    assert redondear_score(Decimal("700.5")) == 701
    assert redondear_score(Decimal("700.4999")) == 700
