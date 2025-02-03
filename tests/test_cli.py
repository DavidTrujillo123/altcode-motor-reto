import json

from motor.cli import main
from tests.conftest import EJEMPLO


def test_evaluar_json(capsys):
    assert main(["evaluar", str(EJEMPLO), "--perfil", "produccion", "--formato", "json"]) == 0
    salida = json.loads(capsys.readouterr().out)
    assert salida["score"] == 759 and salida["perfil"] == "produccion"


def test_archivo_inexistente(capsys):
    assert main(["evaluar", "no-existe.json"]) == 2
    assert "no se pudo leer" in capsys.readouterr().err


def test_version(capsys):
    assert main(["version"]) == 0
    assert capsys.readouterr().out.strip() == "1.4.2"
