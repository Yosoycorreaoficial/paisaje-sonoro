
import copy
import json
from pathlib import Path

import pytest

from motor.escena import a_geojson

RUTA = json.loads(
    (
        Path(__file__).parent.parent
        / "datos"
        / "ruta_ejemplo.json"
    ).read_text(encoding="utf-8")
)


def test_genera_una_feature_por_zona():
    geo = a_geojson(RUTA)
    assert len(geo["features"]) == len(RUTA["zonas"])
    assert geo["reglas"]["max_capas"] == 3


def test_zona_de_silencio_no_tiene_ganancia():
    geo = a_geojson(RUTA)
    pausa = next(
        f for f in geo["features"]
        if f["properties"]["id"] == "pausa"
    )
    assert pausa["properties"]["audio"]["ganancia"] == 0.0


def test_atributos_en_maximo_generan_parametros_audio_validos():
    ruta = copy.deepcopy(RUTA)
    ruta["zonas"][0].update(memoria=1, actividad=1, apertura=1)

    geo = a_geojson(ruta)
    audio = geo["features"][0]["properties"]["audio"]

    assert audio == {
        "base_hz": 185.0,
        "brillo_hz": 3500.0,
        "pulso_hz": 4.0,
        "pulso_prof": 0.6,
        "eco_fb": 0.7,
        "ganancia": 0.8,
    }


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


@pytest.mark.parametrize("valor", ["false", 0, 1, None])
def test_silencio_rechaza_valores_no_booleanos(valor):
    ruta = copy.deepcopy(RUTA)
    ruta["zonas"][0]["silencio"] = valor

    with pytest.raises(ValueError):
        a_geojson(ruta)


@pytest.mark.parametrize("valor", [2.5, 3.5, True, "3"])
def test_max_capas_rechaza_valores_invalidos(valor):
    ruta = copy.deepcopy(RUTA)
    ruta["reglas"]["max_capas"] = valor

    with pytest.raises(ValueError):
        a_geojson(ruta)


def test_max_capas_acepta_entero():
    ruta = copy.deepcopy(RUTA)
    ruta["reglas"]["max_capas"] = 5

    geo = a_geojson(ruta)
    assert geo["reglas"]["max_capas"] == 5


@pytest.mark.parametrize("zonas", [None, {}, "una zona"])
def test_zonas_debe_ser_una_lista(zonas):
    ruta = copy.deepcopy(RUTA)
    ruta["zonas"] = zonas

    with pytest.raises(ValueError):
        a_geojson(ruta)


@pytest.mark.parametrize("valor", [None, "", 123, []])
def test_titulo_rechaza_valores_invalidos(valor):
    ruta = copy.deepcopy(RUTA)
    ruta["titulo"] = valor

    with pytest.raises(ValueError):
        a_geojson(ruta)


def test_reglas_debe_ser_un_objeto():
    ruta = copy.deepcopy(RUTA)
    ruta["reglas"] = []

    with pytest.raises(ValueError):
        a_geojson(ruta)
