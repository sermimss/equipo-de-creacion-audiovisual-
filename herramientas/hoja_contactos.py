#!/usr/bin/env python3
"""Crea hojas de contacto (cuadrículas numeradas) para revisar muchos fotogramas de un vistazo.
El supervisor de continuidad las revisa junto con las hojas de personaje.

  python3 herramientas/hoja_contactos.py T01E01                 # 16x9, 12 por hoja
  python3 herramientas/hoja_contactos.py T01E01 --orientacion 9x16 --por-hoja 10
  python3 herramientas/hoja_contactos.py T01E01 --solo P003 P004 P005
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from comun import dir_episodio, ok, rel, storyboard

FUENTES = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "DejaVuSans-Bold.ttf", "arialbd.ttf",
           "Arial Bold.ttf"]


def fuente(tam):
    for f in FUENTES:
        try:
            return ImageFont.truetype(f, tam)
        except OSError:
            continue
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episodio")
    ap.add_argument("--serie")
    ap.add_argument("--orientacion", default="16x9", choices=["16x9", "9x16"])
    ap.add_argument("--por-hoja", type=int, default=12)
    ap.add_argument("--solo", nargs="*")
    a = ap.parse_args()
    ep = dir_episodio(a.episodio, a.serie)
    cod = a.episodio.upper()
    sb = storyboard(ep)
    planos = [p for p in sb["planos"] if not a.solo or p["id"] in a.solo]
    horizontal = a.orientacion == "16x9"
    tw, th = (480, 270) if horizontal else (216, 384)
    cols = 4 if horizontal else 5
    etiqueta = 34
    f_id, f_txt = fuente(22), fuente(14)
    salida = ep / "revision" / "hojas_contacto"
    salida.mkdir(parents=True, exist_ok=True)
    hojas = []
    for n in range(math.ceil(len(planos) / a.por_hoja)):
        grupo = planos[n * a.por_hoja:(n + 1) * a.por_hoja]
        filas = math.ceil(len(grupo) / cols)
        hoja = Image.new("RGB", (cols * (tw + 12) + 12, filas * (th + etiqueta + 12) + 12), (24, 24, 24))
        d = ImageDraw.Draw(hoja)
        for k, p in enumerate(grupo):
            x = 12 + (k % cols) * (tw + 12)
            y = 12 + (k // cols) * (th + etiqueta + 12)
            ruta = ep / "fotogramas" / a.orientacion / f"{cod}_{p['id']}.jpg"
            if ruta.exists():
                im = Image.open(ruta).convert("RGB")
                im.thumbnail((tw, th))
                hoja.paste(im, (x, y + etiqueta))
            else:
                d.rectangle([x, y + etiqueta, x + tw, y + etiqueta + th], outline=(200, 60, 60), width=3)
                d.text((x + 10, y + etiqueta + 10), "FALTA", fill=(200, 60, 60), font=f_id)
            d.text((x, y + 4), p["id"], fill=(255, 220, 120), font=f_id)
            info = f"{p.get('escena','')} · {', '.join(p.get('personajes_en_plano', [])) or '—'}"
            d.text((x + 70, y + 10), info[: (tw - 70) // 8], fill=(200, 200, 200), font=f_txt)
        destino = salida / f"{cod}_{a.orientacion}_{n+1:02d}.jpg"
        hoja.save(destino, "JPEG", quality=85)
        hojas.append(destino)
    for h in hojas:
        ok(rel(h))


if __name__ == "__main__":
    main()
