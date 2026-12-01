#!/usr/bin/env python3
"""Genera las imágenes de referencia de la serie: cuadro de estilo, hojas de personaje y
placas de locación. Son el ancla visual de TODA la serie: cada fotograma se genera con ellas.

Ejemplos:
  python3 herramientas/generar_referencias.py --estilo
  python3 herramientas/generar_referencias.py --personajes            # todos los que no tengan referencia
  python3 herramientas/generar_referencias.py --personajes socrates --forzar
  python3 herramientas/generar_referencias.py --locaciones
"""
from __future__ import annotations

import argparse
from pathlib import Path

from comun import dir_serie, escribir_json, estilo, leer_json, ok, aviso, rel
import imagen_gemini as ig

SIN_TEXTO = "Absolutely no text, letters, numbers, captions, labels, logos or watermarks anywhere in the image."


def refs_estilo(serie: Path) -> list[Path]:
    return [serie / r for r in estilo(serie).get("referencias", [])]


def bloque_estilo(serie: Path) -> str:
    e = estilo(serie)
    partes = [e.get("prompt_base", "")]
    for k, et in (("paleta", "Color palette"), ("iluminacion", "Lighting"), ("textura", "Texture/medium")):
        if e.get(k):
            partes.append(f"{et}: {e[k]}")
    if e.get("prohibido"):
        partes.append(f"Avoid: {e['prohibido']}")
    return "\n".join(p for p in partes if p)


def generar_estilo(serie: Path, forzar: bool) -> None:
    e = leer_json(serie / "estilo.json")
    destino = serie / "referencias" / "estilo" / "cuadro_estilo.jpg"
    if destino.exists() and not forzar:
        aviso(f"Ya existe {rel(destino)} (usa --forzar para rehacer)")
        return
    prompt = (f"{bloque_estilo(serie)}\n\nCreate a representative STYLE FRAME for this series: "
              f"{e.get('escena_muestra', 'an evocative establishing scene that showcases the art style')}.\n"
              f"Aspect ratio 16:9. {SIN_TEXTO}")
    im = ig.generar(prompt, [], "16:9")
    ig.guardar(ig.ajustar(im, 1920, 1080), destino)
    r = rel(destino).split(f"{serie.name}/", 1)[-1]
    if r not in e.setdefault("referencias", []):
        e["referencias"].insert(0, r)
    escribir_json(serie / "estilo.json", e)
    ok(f"Cuadro de estilo → {rel(destino)}")


def generar_personajes(serie: Path, ids: list[str], forzar: bool) -> None:
    datos = leer_json(serie / "personajes.json")
    for p in datos["personajes"]:
        if ids and p["id"] not in ids:
            continue
        if p.get("referencias") and not forzar:
            continue
        hoja = serie / "referencias" / "personajes" / f"{p['id']}_hoja.jpg"
        retrato = serie / "referencias" / "personajes" / f"{p['id']}_retrato.jpg"
        desc = (f"Character: {p.get('nombre_en') or p['nombre']}. {p['descripcion_visual']}\n"
                f"Wardrobe: {p.get('vestuario', '')}\n"
                f"Immutable traits: {'; '.join(p.get('rasgos_inmutables', []))}")
        prompt_hoja = (f"{bloque_estilo(serie)}\n\nCHARACTER REFERENCE SHEET (model sheet) on a plain neutral "
                       f"background: the SAME character shown full body from the front, three-quarter view, "
                       f"side profile and back, plus one head close-up. Consistent proportions and colors in "
                       f"every view.\n{desc}\nAspect ratio 16:9. {SIN_TEXTO}")
        im = ig.generar(prompt_hoja, refs_estilo(serie) + [serie / r for r in p.get("referencias_usuario", [])], "16:9")
        ig.guardar(ig.ajustar(im, 1920, 1080), hoja)
        prompt_ret = (f"{bloque_estilo(serie)}\n\nCharacter PORTRAIT, chest-up, three-quarter view, neutral "
                      f"expression, plain background. It must be exactly the same character as in the reference "
                      f"sheet.\n{desc}\nAspect ratio 1:1. {SIN_TEXTO}")
        im2 = ig.generar(prompt_ret, [hoja] + refs_estilo(serie)[:1], "1:1")
        ig.guardar(ig.ajustar(im2, 1024, 1024), retrato)
        base = lambda x: rel(x).split(f"{serie.name}/", 1)[-1]
        p["referencias"] = [base(hoja), base(retrato)]
        escribir_json(serie / "personajes.json", datos)
        ok(f"Personaje {p['id']} → {rel(hoja)}, {rel(retrato)}")


def generar_locaciones(serie: Path, ids: list[str], forzar: bool) -> None:
    datos = leer_json(serie / "locaciones.json")
    for l in datos["locaciones"]:
        if ids and l["id"] not in ids:
            continue
        if l.get("referencias") and not forzar:
            continue
        destino = serie / "referencias" / "locaciones" / f"{l['id']}.jpg"
        prompt = (f"{bloque_estilo(serie)}\n\nLOCATION PLATE (establishing wide shot, NO characters, "
                  f"no people): {l.get('nombre_en') or l['nombre']}. {l['descripcion_visual']}\n"
                  f"Fixed elements that must always appear the same: {'; '.join(l.get('elementos_fijos', []))}\n"
                  f"Lighting: {l.get('iluminacion', '')}\nAspect ratio 16:9. {SIN_TEXTO}")
        im = ig.generar(prompt, refs_estilo(serie) + [serie / r for r in l.get("referencias_usuario", [])], "16:9")
        ig.guardar(ig.ajustar(im, 1920, 1080), destino)
        l["referencias"] = [rel(destino).split(f"{serie.name}/", 1)[-1]]
        escribir_json(serie / "locaciones.json", datos)
        ok(f"Locación {l['id']} → {rel(destino)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--serie")
    ap.add_argument("--estilo", action="store_true")
    ap.add_argument("--personajes", nargs="*")
    ap.add_argument("--locaciones", nargs="*")
    ap.add_argument("--forzar", action="store_true", help="rehacer aunque ya existan")
    a = ap.parse_args()
    serie = dir_serie(a.serie)
    print(f"Modelo de imagen: {ig.modelo_activo()}")
    if a.estilo:
        generar_estilo(serie, a.forzar)
    if a.personajes is not None:
        generar_personajes(serie, a.personajes, a.forzar)
    if a.locaciones is not None:
        generar_locaciones(serie, a.locaciones, a.forzar)
    if not (a.estilo or a.personajes is not None or a.locaciones is not None):
        ap.print_help()


if __name__ == "__main__":
    main()
