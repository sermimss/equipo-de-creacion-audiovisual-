#!/usr/bin/env python3
"""Configura la voz del narrador de una serie.

  # Clonar desde tu muestra de audio (mp3/wav/m4a, idealmente 1-3 min, limpia, sin música):
  python3 herramientas/configurar_voz.py --clonar series/<slug>/narrador/muestra.mp3 --nombre "Narrador <serie>"

  # Usar una voz ya existente de tu cuenta/biblioteca de ElevenLabs:
  python3 herramientas/configurar_voz.py --voice-id <ID>

  # Generar las frases de prueba (es/en) con la voz configurada:
  python3 herramientas/configurar_voz.py --probar
"""
from __future__ import annotations

import argparse
from pathlib import Path

from comun import RAIZ, dir_serie, escribir_json, leer_json, ok, rel
import voz_elevenlabs as el

PRUEBA = {
    "es": "En lo profundo de la cueva, cuando la última antorcha se apagaba, Sócrates sonrió y dijo: "
          "—La filosofía es algo increíble. Y nadie, en aquella oscuridad, se atrevió a contradecirlo.",
    "en": "Deep in the cave, as the last torch flickered out, Socrates smiled and said: "
          "—Philosophy is something incredible. And no one, in that darkness, dared to contradict him.",
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--serie")
    ap.add_argument("--clonar", nargs="+", type=Path, help="archivo(s) de muestra")
    ap.add_argument("--nombre", default="Narrador")
    ap.add_argument("--voice-id")
    ap.add_argument("--probar", action="store_true")
    ap.add_argument("--texto", help="texto de prueba propio (español)")
    a = ap.parse_args()

    serie = dir_serie(a.serie)
    p = serie / "narrador.json"
    narr = leer_json(p) if p.exists() else {"voice_settings": {"stability": 0.45, "similarity_boost": 0.8,
                                                              "style": 0.25, "use_speaker_boost": True}}
    if a.clonar:
        muestras = [m if m.is_absolute() else (RAIZ / m) for m in a.clonar]
        narr["voice_id"] = el.clonar(a.nombre, muestras, f"Narrador de la serie {serie.name}")
        narr["muestras"] = [rel(m) for m in muestras]
        ok(f"Voz clonada: {narr['voice_id']}")
    if a.voice_id:
        narr["voice_id"] = a.voice_id
    escribir_json(p, narr)
    if a.probar or a.clonar or a.voice_id:
        textos = dict(PRUEBA)
        if a.texto:
            textos["es"] = a.texto
        for idioma, t in textos.items():
            destino = serie / "narrador" / f"prueba_{idioma}.mp3"
            el.tts(t, narr.get(f"voice_id_{idioma}") or narr["voice_id"], destino,
                   modelo=narr.get("modelo"), ajustes=narr.get("voice_settings"))
            ok(f"Prueba [{idioma}] → {rel(destino)}")


if __name__ == "__main__":
    main()
