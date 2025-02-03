import json
import shutil

from motor.auditoria import huella
from motor.lote import como_csv, evaluar_carpeta, resumen
from tests.conftest import EJEMPLO


def test_lote(tmp_path, produccion, datos):
    shutil.copy(EJEMPLO, tmp_path / "a.json")
    datos["cliente"]["edad"] = 16
    (tmp_path / "b.json").write_text(json.dumps(datos), "utf-8")
    (tmp_path / "c.json").write_text("{", "utf-8")

    filas = evaluar_carpeta(tmp_path, produccion)
    assert [f.score for f in filas] == [759, 0, None]
    assert filas[1].rechazada and "E01_EDAD" in filas[1].motivos
    assert "JSON inválido" in filas[2].error
    assert como_csv(filas).splitlines()[0].startswith("archivo,solicitud_id,score")
    assert resumen(filas).startswith("3 solicitudes · 1 con error · 1 rechazadas")


def test_huella_depende_del_perfil(solicitud, produccion, dev):
    assert huella(solicitud, produccion) == huella(solicitud, produccion)
    assert huella(solicitud, produccion) != huella(solicitud, dev)
