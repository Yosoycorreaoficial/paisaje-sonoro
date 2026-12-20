
"""Motor de escenas sonoras situadas.

Lee una ruta (zonas con atributos del lugar), valida los datos y exporta un
GeoJSON con los parámetros de audio de cada zona. Solo usa la biblioteca estándar.
Los datos inválidos o faltantes detienen la generación: no se asumen valores.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

ESCALA = (0, 2, 4, 7, 9)   # pentatónica mayor, en semitonos
NOTA_BASE_HZ = 110.0       # La2
REGLAS_DEFECTO = {"volumen_maestro": 0.6, "max_capas": 3}


@dataclass(frozen=True)
class Zona:
    id: str
    nombre: str
    lon: float
    lat: float
    radio_m: float
    memoria: float
    actividad: float
    apertura: float
    silencio: bool = False


def _num(valor, nombre, donde, minimo, maximo):
    if (
        isinstance(valor, bool)
        or not isinstance(valor, (int, float))
        or not minimo <= valor <= maximo
    ):
        raise ValueError(
            f"{donde}: '{nombre}' debe ser un número entre "
            f"{minimo} y {maximo} (recibido: {valor!r})"
        )
    return float(valor)


def zona_desde_dict(d: dict) -> Zona:
    if not isinstance(d, dict):
        raise ValueError("Cada zona debe ser un objeto JSON")

    zid = d.get("id")
    if not isinstance(zid, str) or not zid:
        raise ValueError("Toda zona necesita un 'id' de texto")

    donde = f"Zona '{zid}'"
    coords = d.get("coords")

    if not (isinstance(coords, (list, tuple)) and len(coords) == 2):
        raise ValueError(f"{donde}: 'coords' debe ser [lon, lat]")

    silencio = d.get("silencio", False)
    if not isinstance(silencio, bool):
        raise ValueError(
            f"{donde}: 'silencio' debe ser true o false"
        )

    nombre = d.get("nombre")
    if nombre is not None and (
        not isinstance(nombre, str) or not nombre.strip()
    ):
        raise ValueError(
            f"{donde}: 'nombre' debe ser texto no vacío"
        )

    return Zona(
        id=zid,
        nombre=nombre or zid,
        lon=_num(coords[0], "lon", donde, -180, 180),
        lat=_num(coords[1], "lat", donde, -90, 90),
        radio_m=_num(d.get("radio_m"), "radio_m", donde, 5, 200),
        memoria=_num(d.get("memoria"), "memoria", donde, 0, 1),
        actividad=_num(d.get("actividad"), "actividad", donde, 0, 1),
        apertura=_num(d.get("apertura"), "apertura", donde, 0, 1),
        silencio=silencio,
    )


def validar_reglas(reglas: dict | None) -> dict:
    if reglas is not None and not isinstance(reglas, dict):
        raise ValueError("Reglas: 'reglas' debe ser un objeto JSON")

    r = {**REGLAS_DEFECTO, **(reglas or {})}

    r["volumen_maestro"] = _num(
        r["volumen_maestro"],
        "volumen_maestro",
        "Reglas",
        0,
        1,
    )

    max_capas = r["max_capas"]

    if (
        isinstance(max_capas, bool)
        or not isinstance(max_capas, (int, float))
        or not float(max_capas).is_integer()
        or not 1 <= max_capas <= 8
    ):
        raise ValueError(
            "Reglas: 'max_capas' debe ser un entero entre 1 y 8"
        )

    r["max_capas"] = int(max_capas)
    return r


def parametros_audio(z: Zona) -> dict:
    """Traduce los atributos del lugar a parámetros que el cliente sintetiza."""
    grado = min(int(z.apertura * len(ESCALA)), len(ESCALA) - 1)

    return {
        "base_hz": round(NOTA_BASE_HZ * 2 ** (ESCALA[grado] / 12), 2),
        "brillo_hz": round(300 + 3200 * z.apertura, 1),
        "pulso_hz": round(0.4 + 3.6 * z.actividad, 2),
        "pulso_prof": round(0.6 * z.actividad, 2),
        "eco_fb": round(0.15 + 0.55 * z.memoria, 2),
        "ganancia": 0.0 if z.silencio else 0.8,
    }


def a_geojson(ruta: dict) -> dict:
    if not isinstance(ruta, dict):
        raise ValueError("La ruta debe ser un objeto JSON")

    titulo = ruta.get("titulo", "Ruta sin título")
    if not isinstance(titulo, str) or not titulo.strip():
        raise ValueError("La ruta: 'titulo' debe ser texto no vacío")

    entradas = ruta.get("zonas")
    if not isinstance(entradas, list):
        raise ValueError("La ruta necesita una lista 'zonas'")

    zonas = [zona_desde_dict(z) for z in entradas]

    if not zonas:
        raise ValueError("La ruta no tiene zonas")

    ids = [z.id for z in zonas]
    if len(set(ids)) != len(ids):
        raise ValueError("Hay ids de zona repetidos")

    return {
        "type": "FeatureCollection",
        "titulo": titulo,
        "reglas": validar_reglas(ruta.get("reglas")),
        "features": [
            {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [z.lon, z.lat],
                },
                "properties": {
                    "id": z.id,
                    "nombre": z.nombre,
                    "radio_m": z.radio_m,
                    "silencio": z.silencio,
                    "audio": parametros_audio(z),
                },
            }
            for z in zonas
        ],
    }


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(
        description="Genera el GeoJSON de audio de una ruta."
    )
    ap.add_argument(
        "entrada",
        help="JSON de la ruta (ver datos/ruta_ejemplo.json)",
    )
    ap.add_argument("-o", "--salida", default="web/ruta.geojson")
    args = ap.parse_args(argv)

    geo = a_geojson(
        json.loads(Path(args.entrada).read_text(encoding="utf-8"))
    )

    Path(args.salida).write_text(
        json.dumps(geo, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"{len(geo['features'])} zonas -> {args.salida}")


if __name__ == "__main__":
    main()
    
