#!/usr/bin/env python3
"""Control de calidad automático (el "cotejo"). Se ejecuta al cierre de cada fase.

  python3 herramientas/validar.py T01E01 --fase guion
  python3 herramientas/validar.py T01E01 --fase storyboard
  python3 herramientas/validar.py T01E01 --fase produccion
  python3 herramientas/validar.py --serie <slug> --fase serie

Sale con código 1 si hay ERRORES (bloquean la fase). Las ADVERTENCIAS no bloquean.
"""
from __future__ import annotations

import argparse
import difflib
import re
from pathlib import Path

from comun import (config, contar_palabras, dir_episodio, dir_serie, estimar_seg, leer_json, locaciones,
                   normalizar, personajes, storyboard, texto_narrado_de_guion)

errores: list[str] = []
avisos: list[str] = []
PROHIBIDO_EN_PROMPT = re.compile(r"\b(sign|text|caption|letter|written|says|subtitle|logo)\b.*[\"“']", re.I)


def E(m):
    errores.append(m)


def A(m):
    avisos.append(m)


def validar_serie(serie: Path):
    for f in ["serie.json", "biblia.md", "narrador.md", "estilo.json", "personajes.json", "locaciones.json",
              "continuidad.md"]:
        if not (serie / f).exists():
            E(f"Falta {f} en la serie")
    pjs = personajes(serie)
    for pid, p in pjs.items():
        for k in ["nombre", "descripcion_visual", "vestuario", "rasgos_inmutables"]:
            if not p.get(k):
                E(f"Personaje {pid}: falta '{k}'")
        if not p.get("referencias"):
            A(f"Personaje {pid} aún no tiene imágenes de referencia")
        for r in p.get("referencias", []):
            if not (serie / r).exists():
                E(f"Personaje {pid}: no existe la referencia {r}")
    for lid, l in locaciones(serie).items():
        for k in ["nombre", "descripcion_visual"]:
            if not l.get(k):
                E(f"Locación {lid}: falta '{k}'")
        if not l.get("referencias"):
            A(f"Locación {lid} aún no tiene imagen de referencia")
    e = leer_json(serie / "estilo.json") if (serie / "estilo.json").exists() else {}
    if not e.get("prompt_base"):
        E("estilo.json: falta 'prompt_base'")


def validar_guion(ep: Path, idioma="es"):
    g = ep / "02_guion.md"
    if not g.exists():
        E("Falta 02_guion.md")
        return ""
    texto = texto_narrado_de_guion(g.read_text(encoding="utf-8"))
    seg = estimar_seg(texto, idioma)
    c = dict(config()["episodio"])
    sj = ep.parents[3] / "serie.json"  # ENN → episodios → TNN → temporadas → serie
    if sj.exists() and leer_json(sj).get("duracion_episodio_min"):
        lo, hi = leer_json(sj)["duracion_episodio_min"]
        c["duracion_min_seg"], c["duracion_max_seg"] = lo * 60, hi * 60
    if seg < c["duracion_min_seg"] * 0.95:
        E(f"Guion corto: ~{seg/60:.1f} min estimados ({contar_palabras(texto)} palabras). Objetivo "
          f"{c['duracion_min_seg']/60:.0f}-{c['duracion_max_seg']/60:.0f} min")
    elif seg > c["duracion_max_seg"] * 1.05:
        E(f"Guion largo: ~{seg/60:.1f} min estimados ({contar_palabras(texto)} palabras)")
    else:
        print(f"   Guion: {contar_palabras(texto)} palabras ≈ {seg/60:.1f} min")
    if re.search(r"\[(PENDIENTE|TODO|XX)\]", g.read_text(encoding="utf-8"), re.I):
        E("El guion tiene marcas [PENDIENTE]/[TODO]")
    return texto


def validar_storyboard(serie: Path, ep: Path):
    sb = storyboard(ep)
    pjs, locs = personajes(serie), locaciones(serie)
    escenas = {e["id"] for e in sb.get("escenas", [])}
    c = config()["episodio"]
    ids = [p.get("id") for p in sb.get("planos", [])]
    if not ids:
        E("El storyboard no tiene planos")
        return
    esperados = [f"P{i:03d}" for i in range(1, len(ids) + 1)]
    if ids != esperados:
        E("Los IDs de plano deben ser consecutivos P001, P002… (renumera con storyboard_a_md.py --renumerar)")
    for p in sb["planos"]:
        pid = p.get("id", "?")
        for k in ["escena", "texto_es", "locacion", "camara", "prompt_visual", "accion"]:
            if not p.get(k):
                E(f"{pid}: falta '{k}'")
        if p.get("escena") and p["escena"] not in escenas:
            E(f"{pid}: escena '{p['escena']}' no está declarada en 'escenas'")
        if p.get("locacion") and p["locacion"] not in locs:
            E(f"{pid}: locación '{p['locacion']}' no existe en locaciones.json")
        for x in p.get("personajes_en_plano", []):
            if x not in pjs:
                E(f"{pid}: personaje '{x}' no existe en personajes.json")
        if p.get("personaje_habla") and p["personaje_habla"] not in pjs:
            E(f"{pid}: personaje_habla '{p['personaje_habla']}' no existe")
        s = estimar_seg(p.get("texto_es", ""))
        if s > c["segundos_por_plano_max"]:
            A(f"{pid}: ~{s:.1f}s de texto en un solo fotograma (máx. recomendado {c['segundos_por_plano_max']}s)")
        if 0 < s < c["segundos_por_plano_min"] * 0.6 and not p.get("duracion_minima"):
            A(f"{pid}: plano muy breve (~{s:.1f}s); considera unirlo o darle 'duracion_minima'")
        if PROHIBIDO_EN_PROMPT.search(p.get("prompt_visual", "")):
            A(f"{pid}: el prompt parece pedir texto escrito en la imagen (las imágenes deben ir sin texto)")
        cam = p.get("camara", {})
        for k in ["encuadre", "angulo", "lente", "movimiento"]:
            if not cam.get(k):
                E(f"{pid}: camara.{k} vacío")

    # Cobertura: el storyboard debe contener EXACTAMENTE el guion aprobado, en orden.
    texto_guion = validar_guion(ep)
    if texto_guion:
        a = normalizar(texto_guion)
        b = normalizar(" ".join(p.get("texto_es", "") for p in sb["planos"]))
        if a != b:
            sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
            for op, i1, i2, j1, j2 in sm.get_opcodes():
                if op != "equal":
                    E(f"Storyboard ≠ guion ({op}): guion «{' '.join(a[max(0,i1-3):i2+3])}» vs "
                      f"storyboard «{' '.join(b[max(0,j1-3):j2+3])}»")
                    break
            E(f"Cobertura de texto: {sm.ratio()*100:.1f}% (debe ser 100%)")
        else:
            print(f"   Cobertura guion→planos: 100% · {len(ids)} planos")
    # Secuencia de escenas sin saltos (una escena no reaparece después de cerrarse)
    vistas, prev = [], None
    for p in sb["planos"]:
        if p.get("escena") != prev:
            if p.get("escena") in vistas:
                A(f"La escena {p.get('escena')} reaparece en {p['id']} tras haberse cerrado")
            vistas.append(p.get("escena"))
            prev = p.get("escena")
    total = sum(estimar_seg(p.get("texto_es", "")) for p in sb["planos"])
    print(f"   Duración estimada: {total/60:.1f} min · promedio {total/len(ids):.1f}s por plano")


def validar_produccion(serie: Path, ep: Path):
    sb = storyboard(ep)
    cod = ep.parent.parent.name + ep.name  # T01 + E01
    c = config()
    idiomas = [c["idiomas"]["principal"]] + c["idiomas"]["secundarios"]
    for p in sb["planos"]:
        for o in ("16x9", "9x16"):
            if not (ep / "fotogramas" / o / f"{cod}_{p['id']}.jpg").exists():
                E(f"{p['id']}: falta fotograma {o}")
        if p.get("estado_imagen") == "rechazada":
            E(f"{p['id']}: imagen rechazada por continuidad sin rehacer")
        for i in idiomas:
            if not p.get(f"texto_{i}"):
                E(f"{p['id']}: falta texto_{i}")
            d = ep / "audio" / i / "duraciones.json"
            if not d.exists() or p["id"] not in leer_json(d):
                E(f"{p['id']}: falta audio [{i}]")
    if not (ep / "revision" / "revision_visual.md").exists():
        E("Falta revision/revision_visual.md (revisión del supervisor de continuidad)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episodio", nargs="?")
    ap.add_argument("--serie")
    ap.add_argument("--fase", required=True, choices=["serie", "guion", "storyboard", "produccion"])
    a = ap.parse_args()
    serie = dir_serie(a.serie)
    print(f"▶ Validación fase '{a.fase}'")
    if a.fase == "serie":
        validar_serie(serie)
    else:
        if not a.episodio:
            ap.error("indica el episodio, p. ej. T01E01")
        ep = dir_episodio(a.episodio, a.serie)
        if a.fase == "guion":
            validar_guion(ep)
        elif a.fase == "storyboard":
            validar_storyboard(serie, ep)
        else:
            validar_storyboard(serie, ep)
            validar_produccion(serie, ep)
    for m in avisos:
        print(f"  ADVERTENCIA: {m}")
    for m in errores:
        print(f"  ERROR: {m}")
    print(f"■ {len(errores)} errores · {len(avisos)} advertencias")
    raise SystemExit(1 if errores else 0)


if __name__ == "__main__":
    main()
