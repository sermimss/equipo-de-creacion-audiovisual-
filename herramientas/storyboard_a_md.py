#!/usr/bin/env python3
"""Convierte 03_storyboard.json en 03_storyboard.md (legible para aprobar) y opcionalmente renumera.

  python3 herramientas/storyboard_a_md.py T01E01
  python3 herramientas/storyboard_a_md.py T01E01 --renumerar    # P001, P002… en orden
"""
from __future__ import annotations

import argparse

from comun import dir_episodio, estimar_seg, guardar_storyboard, ok, rel, storyboard, tc


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episodio")
    ap.add_argument("--serie")
    ap.add_argument("--renumerar", action="store_true")
    a = ap.parse_args()
    ep = dir_episodio(a.episodio, a.serie)
    sb = storyboard(ep)
    if a.renumerar:
        for i, p in enumerate(sb["planos"], 1):
            p["id"] = f"P{i:03d}"
        guardar_storyboard(ep, sb)
        ok("Planos renumerados")
    escenas = {e["id"]: e for e in sb.get("escenas", [])}
    total = sum(estimar_seg(p.get("texto_es", "")) for p in sb["planos"])
    out = [f"# Storyboard {a.episodio.upper()} — {sb.get('titulo', '')}", "",
           f"**{len(sb['planos'])} planos · {len(escenas)} escenas · duración estimada {tc(total)}**", ""]
    t, prev = 0.0, None
    for p in sb["planos"]:
        if p.get("escena") != prev:
            e = escenas.get(p.get("escena"), {})
            out += ["", f"## {p.get('escena')} · {e.get('titulo', '')}",
                    f"_Locación: {e.get('locacion', '')} · Momento: {e.get('momento', '')}_  ",
                    f"_{e.get('resumen', '')}_", "",
                    "| Plano | ~t | Narración | Visual | Cámara |", "|---|---|---|---|---|"]
            prev = p.get("escena")
        s = estimar_seg(p.get("texto_es", ""))
        cam = p.get("camara", {})
        camara = " · ".join(x for x in [cam.get("encuadre"), cam.get("angulo"), cam.get("lente"),
                                        cam.get("movimiento")] if x)
        pj = ", ".join(p.get("personajes_en_plano", []))
        celda = lambda x: (x or "").replace("|", "/").replace("\n", " ")
        out.append(f"| **{p['id']}** | {tc(t)[3:8]} ({s:.1f}s) | {celda(p.get('texto_es'))} | "
                   f"{celda(p.get('accion'))}{' — ' + pj if pj else ''} | {celda(camara)} |")
        t += s
    (ep / "03_storyboard.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    ok(rel(ep / "03_storyboard.md"))


if __name__ == "__main__":
    main()
