#!/usr/bin/env python3
"""Crea la estructura de una serie nueva (y/o temporada / episodio) a partir de las plantillas.

  python3 herramientas/nueva_serie.py --serie el-oraculo --titulo "El Oráculo"
  python3 herramientas/nueva_serie.py --serie el-oraculo --temporada 1 --episodios 8
  python3 herramientas/nueva_serie.py --serie el-oraculo --episodio T01E03
"""
from __future__ import annotations

import argparse
import shutil

from comun import RAIZ, SERIES, config, escribir_json, leer_json, ok, parse_codigo, rel

PLANTILLAS = RAIZ / "plantillas"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--serie", required=True, help="slug en minúsculas-con-guiones")
    ap.add_argument("--titulo")
    ap.add_argument("--temporada", type=int)
    ap.add_argument("--episodios", type=int)
    ap.add_argument("--episodio", help="código T01E03 para crear la carpeta de un episodio")
    ap.add_argument("--activar", action="store_true", default=True)
    a = ap.parse_args()

    serie = SERIES / a.serie
    if not serie.exists():
        shutil.copytree(PLANTILLAS / "serie", serie)
        sj = leer_json(serie / "serie.json")
        sj.update({"slug": a.serie, "titulo": a.titulo or a.serie})
        escribir_json(serie / "serie.json", sj)
        ok(f"Serie creada en {rel(serie)}")
    if a.activar:
        c = config()
        c["serie_activa"] = a.serie
        escribir_json(RAIZ / "estudio.json", c)
    if a.temporada:
        tdir = serie / "temporadas" / f"T{a.temporada:02d}"
        tdir.mkdir(parents=True, exist_ok=True)
        tj_p = tdir / "temporada.json"
        if not tj_p.exists():
            escribir_json(tj_p, {"numero": a.temporada, "titulo": "", "premisa": "",
                                 "episodios": [{"numero": i, "codigo": f"T{a.temporada:02d}E{i:02d}", "titulo": "",
                                                "sinopsis": "", "personajes": [], "locaciones": []}
                                               for i in range(1, (a.episodios or 0) + 1)]})
            shutil.copy(PLANTILLAS / "temporada.md", tdir / "temporada.md")
            ok(f"Temporada creada en {rel(tdir)}")
    if a.episodio:
        t, e = parse_codigo(a.episodio)
        ep = serie / "temporadas" / f"T{t:02d}" / "episodios" / f"E{e:02d}"
        if not ep.exists():
            shutil.copytree(PLANTILLAS / "episodio", ep)
            ok(f"Episodio creado en {rel(ep)}")


if __name__ == "__main__":
    main()
