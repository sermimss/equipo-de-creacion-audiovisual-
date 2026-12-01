#!/usr/bin/env python3
"""Genera la locución del narrador plano por plano (un clip por fotograma) y mide su duración.
La duración real de cada clip define cuánto dura cada imagen en la línea de tiempo.

Ejemplos:
  python3 herramientas/generar_voz.py T01E01                 # español e inglés
  python3 herramientas/generar_voz.py T01E01 --idioma es
  python3 herramientas/generar_voz.py T01E01 --solo P012 --forzar
"""
from __future__ import annotations

import argparse
import hashlib

from comun import (aviso, config, dir_episodio, dir_serie, error, escribir_json, leer_json, ok, rel,
                   storyboard)
import voz_elevenlabs as el


def texto_tts(plano: dict, idioma: str) -> str:
    return (plano.get(f"tts_{idioma}") or plano.get(f"texto_{idioma}") or "").strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episodio")
    ap.add_argument("--serie")
    ap.add_argument("--idioma", default="todos", help="es, en o todos")
    ap.add_argument("--solo", nargs="*")
    ap.add_argument("--forzar", action="store_true")
    a = ap.parse_args()

    serie = dir_serie(a.serie)
    ep = dir_episodio(a.episodio, a.serie)
    cod = a.episodio.upper()
    sb = storyboard(ep)
    narr_p = serie / "narrador.json"
    if not narr_p.exists():
        error("Falta narrador.json en la serie. Corre /voz primero.")
    narr = leer_json(narr_p)
    c = config()
    idiomas = [c["idiomas"]["principal"]] + c["idiomas"]["secundarios"] if a.idioma == "todos" else [a.idioma]

    fallos = []
    for idioma in idiomas:
        voice_id = narr.get(f"voice_id_{idioma}") or narr.get("voice_id")
        if not voice_id:
            error("narrador.json no tiene voice_id. Corre /voz.")
        modelo = narr.get("modelo") or c["voz"]["modelo"]
        carpeta = ep / "audio" / idioma
        dur_p, ali_p = carpeta / "duraciones.json", carpeta / "alineacion.json"
        duraciones = leer_json(dur_p) if dur_p.exists() else {}
        alineaciones = leer_json(ali_p) if ali_p.exists() else {}
        planos = sb["planos"]
        print(f"[{idioma}] voz {voice_id} · modelo {modelo} · {len(planos)} planos")
        for i, plano in enumerate(planos):
            pid = plano["id"]
            if a.solo and pid not in a.solo:
                continue
            texto = texto_tts(plano, idioma)
            if not texto:
                aviso(f"{pid} no tiene texto en '{idioma}', se omite")
                fallos.append(f"{pid}/{idioma}")
                continue
            h = hashlib.sha1(f"{texto}|{voice_id}|{modelo}".encode()).hexdigest()[:12]
            destino = carpeta / f"{cod}_{pid}_{idioma}.mp3"
            if not a.forzar and destino.exists() and duraciones.get(pid, {}).get("hash") == h:
                continue
            ajustes = dict(narr.get("voice_settings", {}))
            if plano.get("personaje_habla"):
                pj = next((p for p in leer_json(serie / "personajes.json")["personajes"]
                           if p["id"] == plano["personaje_habla"]), {})
                ajustes.update(pj.get("voice_settings_imitacion", {}))
            try:
                ali = el.tts(texto, voice_id, destino, modelo=modelo, ajustes=ajustes or None,
                             texto_previo=texto_tts(planos[i - 1], idioma) if i > 0 else None,
                             texto_siguiente=texto_tts(planos[i + 1], idioma) if i + 1 < len(planos) else None)
                duraciones[pid] = {"seg": round(el.duracion(destino, ali), 3), "hash": h,
                                   "archivo": destino.name}
                alineaciones[pid] = ali
                escribir_json(dur_p, duraciones)
                escribir_json(ali_p, alineaciones)
                ok(f"{pid} [{idioma}] {duraciones[pid]['seg']:.2f}s")
            except Exception as e:  # noqa: BLE001
                aviso(f"{pid} [{idioma}]: {e}")
                fallos.append(f"{pid}/{idioma}")
        total = sum(d["seg"] for k, d in duraciones.items() if any(p["id"] == k for p in planos))
        ok(f"[{idioma}] locución total: {total/60:.2f} min → {rel(carpeta)}")
    if fallos:
        aviso(f"Fallaron: {' '.join(fallos)}")
        raise SystemExit(2)


if __name__ == "__main__":
    main()
