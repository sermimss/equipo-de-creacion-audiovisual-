#!/usr/bin/env python3
"""Muestra el estado de la producción: series, temporadas, episodios y en qué fase va cada uno.

  python3 herramientas/estado.py            # serie activa
  python3 herramientas/estado.py --todas
"""
from __future__ import annotations

import argparse

from comun import SERIES, config, leer_json

FASES = [
    ("00_propuesta.md", "propuesta"),
    ("02_guion.md", "guion"),
    ("03_storyboard.json", "storyboard"),
    ("fotogramas/16x9", "fotogramas"),
    ("audio/es/duraciones.json", "voz"),
    ("entrega", "entrega"),
]


def fase_episodio(ep):
    aprob = leer_json(ep / "aprobaciones.json") if (ep / "aprobaciones.json").exists() else {}
    hecho = [n for f, n in FASES if (ep / f).exists()]
    ultima = hecho[-1] if hecho else "sin empezar"
    marcas = " ".join(f"✔{k}" for k in aprob)
    return ultima, marcas


def mostrar(serie):
    sj = leer_json(serie / "serie.json") if (serie / "serie.json").exists() else {}
    print(f"\n■ {sj.get('titulo', serie.name)}  [{serie.name}]")
    aprob_serie = leer_json(serie / "aprobaciones.json") if (serie / "aprobaciones.json").exists() else {}
    if aprob_serie:
        print("  Aprobado: " + ", ".join(aprob_serie))
    for tdir in sorted((serie / "temporadas").glob("T*")):
        tj = leer_json(tdir / "temporada.json") if (tdir / "temporada.json").exists() else {}
        print(f"  {tdir.name} · {tj.get('titulo', '')} ({len(tj.get('episodios', []))} episodios)")
        for e in tj.get("episodios", []):
            ep = tdir / "episodios" / f"E{e['numero']:02d}"
            ultima, marcas = fase_episodio(ep) if ep.exists() else ("sin empezar", "")
            print(f"    {tdir.name}E{e['numero']:02d}  {e.get('titulo', ''):<40} → {ultima:<11} {marcas}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--todas", action="store_true")
    a = ap.parse_args()
    activa = config().get("serie_activa")
    series = sorted(d for d in SERIES.glob("*") if d.is_dir())
    if not series:
        print("No hay series todavía. Empieza con /temporada.")
        return
    for s in series:
        if a.todas or s.name == activa or not activa:
            mostrar(s)
    print(f"\nSerie activa: {activa}")


if __name__ == "__main__":
    main()
