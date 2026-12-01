#!/usr/bin/env python3
"""Genera los fotogramas de un episodio a partir de 03_storyboard.json.

Cada fotograma se genera con: estilo de la serie + locación fija + hojas de personaje +
el plano anterior de la misma escena (continuidad) + indicaciones de cámara.
La versión vertical 9:16 se recompone a partir de la horizontal (o se recorta, según estudio.json).

Ejemplos:
  python3 herramientas/generar_fotogramas.py T01E01 --simular          # sólo escribe los prompts
  python3 herramientas/generar_fotogramas.py T01E01 --paralelo 3
  python3 herramientas/generar_fotogramas.py T01E01 --solo P004 P017 --forzar
  python3 herramientas/generar_fotogramas.py T01E01 --orientacion 9x16
"""
from __future__ import annotations

import argparse
import threading
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from comun import (aviso, config, dir_episodio, dir_serie, guardar_storyboard, locaciones, ok,
                   personajes, rel, storyboard)
from generar_referencias import SIN_TEXTO, bloque_estilo, refs_estilo
import imagen_gemini as ig

candado = threading.Lock()


def ruta_fotograma(ep: Path, cod: str, pid: str, orient: str) -> Path:
    return ep / "fotogramas" / orient / f"{cod}_{pid}.jpg"


def construir_prompt(serie: Path, plano: dict, escena: dict, pjs: dict, locs: dict) -> str:
    cam = plano.get("camara", {})
    loc = locs.get(plano.get("locacion") or escena.get("locacion"), {})
    lineas = [bloque_estilo(serie), "", f"SCENE: {plano['prompt_visual']}"]
    if plano.get("accion"):
        lineas.append(f"ACTION (story beat): {plano['accion']}")
    lineas.append("CAMERA: " + ", ".join(x for x in [cam.get("encuadre"), cam.get("angulo"),
                                                     cam.get("lente") and f"{cam['lente']} lens"] if x))
    if cam.get("composicion"):
        lineas.append(f"COMPOSITION: {cam['composicion']}")
    luz = plano.get("iluminacion") or loc.get("iluminacion")
    momento = plano.get("momento") or escena.get("momento")
    if luz or momento:
        lineas.append("LIGHTING: " + "; ".join(x for x in [luz, momento and f"time of day: {momento}"] if x))
    if loc:
        lineas.append(f"LOCATION (must match the location reference): {loc.get('nombre_en') or loc['nombre']}. "
                      f"{loc['descripcion_visual']} Fixed elements: {'; '.join(loc.get('elementos_fijos', []))}")
    en_plano = plano.get("personajes_en_plano", [])
    if en_plano:
        lineas.append("CHARACTERS (must match their reference sheets EXACTLY: face, age, hair, body, wardrobe, colors):")
        for pid in en_plano:
            p = pjs.get(pid)
            if p:
                vest = plano.get("vestuario", {}).get(pid) or p.get("vestuario", "")
                lineas.append(f"- {p.get('nombre_en') or p['nombre']}: {p['descripcion_visual']} Wearing: {vest}. "
                              f"Never change: {'; '.join(p.get('rasgos_inmutables', []))}")
    else:
        lineas.append("No characters visible unless described in SCENE.")
    if plano.get("continuidad"):
        lineas.append("CONTINUITY: " + " | ".join(plano["continuidad"]))
    lineas.append(f"Cinematic still frame, aspect ratio 16:9. {SIN_TEXTO}")
    return "\n".join(lineas)


def referencias(serie: Path, ep: Path, cod: str, plano: dict, anterior: dict | None, pjs: dict, locs: dict) -> list[Path]:
    refs: list[Path] = []
    for pid in plano.get("personajes_en_plano", []):
        r = pjs.get(pid, {}).get("referencias", [])
        if r:
            refs.append(serie / r[0])
    loc = locs.get(plano.get("locacion"), {})
    if loc.get("referencias"):
        refs.append(serie / loc["referencias"][0])
    if anterior is not None and config()["imagen"].get("usar_plano_anterior", True):
        refs.append(ruta_fotograma(ep, cod, anterior["id"], "16x9"))
    refs += refs_estilo(serie)[:1]
    for pid in plano.get("personajes_en_plano", []):
        r = pjs.get(pid, {}).get("referencias", [])
        if len(r) > 1:
            refs.append(serie / r[1])
    for x in plano.get("referencias_extra", []):
        refs.append((serie / x) if (serie / x).exists() else ep / x)
    vistos, unicos = set(), []
    for r in refs:
        if r.exists() and r not in vistos:
            vistos.add(r)
            unicos.append(r)
    return unicos


def procesar_escena(args, serie, ep, cod, planos, escenas, pjs, locs, sb, fallos):
    c = config()
    W, H = c["video"]["horizontal"]
    VW, VH = c["video"]["vertical"]
    anterior = None
    for plano in planos:
        pid = plano["id"]
        elegido = not args.solo or pid in args.solo
        escena = escenas.get(plano.get("escena"), {})
        prompt = construir_prompt(serie, plano, escena, pjs, locs)
        h = ruta_fotograma(ep, cod, pid, "16x9")
        v = ruta_fotograma(ep, cod, pid, "9x16")
        dir_prompts = ep / "fotogramas" / "prompts"
        dir_prompts.mkdir(parents=True, exist_ok=True)
        if elegido:
            (dir_prompts / f"{pid}.txt").write_text(prompt + "\n\nREFERENCIAS:\n" + "\n".join(
                rel(r) for r in referencias(serie, ep, cod, plano, anterior, pjs, locs)) + "\n", encoding="utf-8")
        if elegido and not args.simular:
            try:
                if args.orientacion in ("16x9", "ambas") and (args.forzar or not h.exists()):
                    im = ig.generar(prompt, referencias(serie, ep, cod, plano, anterior, pjs, locs), "16:9")
                    ig.guardar(ig.ajustar(im, W, H), h)
                    ok(f"{pid} 16x9")
                if args.orientacion in ("9x16", "ambas") and (args.forzar or not v.exists()):
                    if not h.exists():
                        raise RuntimeError("falta la versión 16x9 para derivar la vertical")
                    cam = plano.get("camara", {})
                    foco = float(cam.get("foco_vertical", 0.5))
                    if c["imagen"].get("vertical", "regenerar") == "recortar":
                        from PIL import Image
                        ig.guardar(ig.ajustar(Image.open(h).convert("RGB"), VW, VH, foco_x=foco), v)
                    else:
                        pv = (f"Recompose the FIRST reference image as a VERTICAL 9:16 frame for mobile. Keep "
                              f"exactly the same scene, characters, faces, wardrobe, props, lighting, palette and "
                              f"art style. Extend the background naturally above and below. Main subject placement: "
                              f"{cam.get('composicion_vertical') or 'centered, readable on a phone screen'}.\n"
                              f"Scene for context: {plano['prompt_visual']}\n{SIN_TEXTO}")
                        refs_v = [h] + [serie / pjs[p]["referencias"][0] for p in plano.get("personajes_en_plano", [])
                                        if pjs.get(p, {}).get("referencias")]
                        ig.guardar(ig.ajustar(ig.generar(pv, refs_v, "9:16"), VW, VH), v)
                    ok(f"{pid} 9x16")
                with candado:
                    plano["estado_imagen"] = "generada"
                    plano.pop("notas_revision", None) if args.forzar else None
                    guardar_storyboard(ep, sb)
            except Exception as e:  # noqa: BLE001
                aviso(f"{pid}: {e}")
                with candado:
                    fallos.append(pid)
        anterior = plano


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episodio", help="código, p. ej. T01E01")
    ap.add_argument("--serie")
    ap.add_argument("--solo", nargs="*", help="IDs de plano a (re)generar")
    ap.add_argument("--orientacion", choices=["16x9", "9x16", "ambas"], default="ambas")
    ap.add_argument("--forzar", action="store_true", help="sobrescribir imágenes existentes")
    ap.add_argument("--simular", action="store_true", help="sólo escribir prompts, sin llamar a la API")
    ap.add_argument("--paralelo", type=int, default=2, help="escenas en paralelo (por defecto 2)")
    a = ap.parse_args()

    serie = dir_serie(a.serie)
    ep = dir_episodio(a.episodio, a.serie)
    cod = a.episodio.upper()
    sb = storyboard(ep)
    pjs, locs = personajes(serie), locaciones(serie)
    escenas = {e["id"]: e for e in sb.get("escenas", [])}
    por_escena: "OrderedDict[str, list]" = OrderedDict()
    for p in sb["planos"]:
        por_escena.setdefault(p.get("escena", "S00"), []).append(p)

    print(f"Modelo: {ig.modelo_activo()} · planos: {len(sb['planos'])} · escenas: {len(por_escena)}")
    fallos: list[str] = []
    with ThreadPoolExecutor(max_workers=max(1, a.paralelo)) as ex:
        for f in [ex.submit(procesar_escena, a, serie, ep, cod, ps, escenas, pjs, locs, sb, fallos)
                  for ps in por_escena.values()]:
            f.result()
    if a.simular:
        ok(f"Prompts escritos en {rel(ep / 'fotogramas' / 'prompts')}")
    if fallos:
        aviso(f"Fallaron {len(fallos)} planos: {' '.join(sorted(fallos))}. Reintenta con --solo.")
        raise SystemExit(2)
    ok("Fotogramas listos.")


if __name__ == "__main__":
    main()
