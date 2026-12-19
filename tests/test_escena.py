import copy
import json
from pathlib import Path

import pytest

from motor.escena import a_geojson

RUTA = json.loads((Path(__file__).parent.parent / "datos" / "ruta_ejemplo.json").read_text(encoding="utf-8"))


def test_genera_una_feature_por_zona():
    geo = a_geojson(RUTA)
    assert len(geo["features"]) == len(RUTA["zonas"])
    assert geo["reglas"]["max_capas"] == 3


def test_zona_de_silencio_no_tiene_ganancia():
    geo = a_geojson(RUTA)
    pausa = next(f for f in geo["features"] if f["properties"]["id"] == "pausa")
    assert pausa["properties"]["audio"]["ganancia"] == 0.0


def test_atributo_fuera_de_rango_falla():
    ruta = copy.deepcopy(RUTA)
    ruta["zonas"][0]["memoria"] = 1.5
    with pytest.raises(ValueError):
        a_geojson(ruta)


def test_atributo_faltante_falla():
    ruta = copy.deepcopy(RUTA)
    del ruta["zonas"][0]["actividad"]
    with pytest.raises(ValueError):
        a_geojson(ruta)


def test_ids_repetidos_fallan():
    ruta = copy.deepcopy(RUTA)
    ruta["zonas"][1]["id"] = ruta["zonas"][0]["id"]
    with pytest.raises(ValueError):
        a_geojson(ruta)
