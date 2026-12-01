#!/usr/bin/env python3
"""Monta la entrega final de un episodio para DaVinci Resolve.

Genera en <episodio>/entrega/:
  - <COD>_<IDIOMA>_16x9.fcpxml y <COD>_<IDIOMA>_9x16.fcpxml  → File ▸ Import ▸ Timeline
      (cada fotograma con su clip de voz enganchado debajo y un marcador con la nota de cámara)
  - <COD>_<IDIOMA>_16x9.srt y <COD>_<IDIOMA>_9x16.srt         → subtítulos sincronizados con la voz
  - <COD>_narracion_<IDIOMA>.wav                               → pista de narración completa (si hay ffmpeg)
  - <COD>_planos.csv                                           → lista de planos con tiempos
  - <COD>_documento_final.md / .html                           → guion final + fotogramas + tiempos

Si todavía no hay locución, usa --sin-audio y los tiempos se estiman por palabras.

  python3 herramientas/exportar_davinci.py T01E01
  python3 herramientas/exportar_davinci.py T01E01 --ruta-local "D:/Producciones/productora-narrativa"
"""
from __future__ import annotations

import argparse
import csv
import html
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path, PurePosixPath, PureWindowsPath
from urllib.parse import quote

from comun import (RAIZ, a_frames, aviso, config, dir_episodio, dir_serie, error, estimar_seg,
                   fps_fraccion, leer_json, ok, rel, storyboard, tc)

ORIENT = {"16x9": "horizontal", "9x16": "vertical"}


# --------------------------------------------------------------------------- rutas para la máquina del editor
def url_archivo(p: Path, ruta_local: str | None) -> str:
    p = Path(p).resolve()
    if ruta_local:
        relativa = p.relative_to(RAIZ).as_posix()
        if re.match(r"^[A-Za-z]:[\\/]", ruta_local):  # Windows
            base = PureWindowsPath(ruta_local).as_posix().rstrip("/")
            return "file:///" + quote(f"{base}/{relativa}", safe="/:")
        return "file://" + quote(str(PurePosixPath(ruta_local) / relativa), safe="/")
    return "file://" + quote(str(p), safe="/")


def t(frames: int, fd: Fraction) -> str:
    # Siempre en múltiplos exactos del frame (N*num/den), como espera FCPXML/Resolve.
    if frames == 0:
        return "0s"
    return f"{frames * fd.numerator}/{fd.denominator}s"


# --------------------------------------------------------------------------- línea de tiempo
def calcular_linea(sb: dict, ep: Path, idioma: str, sin_audio: bool, fd: Fraction) -> list[dict]:
    c = config()
    pausa, pausa_esc = c["voz"]["pausa_entre_planos"], c["voz"]["pausa_cambio_escena"]
    dur_p = ep / "audio" / idioma / "duraciones.json"
    duraciones = leer_json(dur_p) if dur_p.exists() and not sin_audio else {}
    ali_p = ep / "audio" / idioma / "alineacion.json"
    alineaciones = leer_json(ali_p) if ali_p.exists() and not sin_audio else {}
    linea, cursor = [], 0
    planos = sb["planos"]
    for i, p in enumerate(planos):
        texto = p.get(f"texto_{idioma}") or ""
        d = duraciones.get(p["id"])
        if d:
            audio_seg, audio = d["seg"], ep / "audio" / idioma / d["archivo"]
        else:
            if not sin_audio:
                aviso(f"{p['id']} sin audio [{idioma}]; se estima por palabras")
            audio_seg, audio = estimar_seg(texto, idioma), None
        ultimo = i + 1 == len(planos)
        cambio = not ultimo and planos[i + 1].get("escena") != p.get("escena")
        extra = p.get("pausa_extra", 0) + (pausa_esc if cambio else pausa) + (1.0 if ultimo else 0)
        dur_seg = max(audio_seg + extra, float(p.get("duracion_minima", 0)))
        frames = a_frames(dur_seg, fd)
        audio_frames = min(frames, int(Fraction(audio_seg).limit_denominator(100000) / fd)) if audio else 0
        linea.append({"plano": p, "inicio": cursor, "frames": frames, "audio": audio,
                      "audio_frames": audio_frames, "audio_seg": audio_seg,
                      "alineacion": alineaciones.get(p["id"]), "texto": texto})
        cursor += frames
    return linea


# --------------------------------------------------------------------------- FCPXML
def fcpxml(linea, ep, cod, idioma, orient, fd, ruta_local) -> str:
    c = config()
    w, h = c["video"][ORIENT[orient]]
    fps_nombre = round(1 / float(fd))
    raiz = ET.Element("fcpxml", version="1.8")
    rec = ET.SubElement(raiz, "resources")
    ET.SubElement(rec, "format", id="r1", name=f"FFVideoFormat{h if orient == '16x9' else w}p{fps_nombre}",
                  frameDuration=t(1, fd), width=str(w), height=str(h))
    ET.SubElement(rec, "format", id="r2", name="FFVideoFormatRateUndefined", width=str(w), height=str(h))
    n = 3
    ids = {}
    for item in linea:
        pid = item["plano"]["id"]
        img = ep / "fotogramas" / orient / f"{cod}_{pid}.jpg"
        if not img.exists():
            aviso(f"Falta la imagen {rel(img)} (quedará offline en Resolve)")
        ids[(pid, "img")] = f"r{n}"
        ET.SubElement(rec, "asset", id=f"r{n}", name=img.stem, start="0s", duration="0s", hasVideo="1",
                      format="r2", src=url_archivo(img, ruta_local))
        n += 1
        if item["audio"]:
            ids[(pid, "aud")] = f"r{n}"
            ET.SubElement(rec, "asset", id=f"r{n}", name=item["audio"].stem, start="0s",
                          duration=t(a_frames(item["audio_seg"], fd), fd), hasAudio="1",
                          audioSources="1", audioChannels="1", audioRate="44100",
                          src=url_archivo(item["audio"], ruta_local))
            n += 1
    total = sum(i["frames"] for i in linea)
    lib = ET.SubElement(raiz, "library")
    ev = ET.SubElement(lib, "event", name=cod)
    proj = ET.SubElement(ev, "project", name=f"{cod}_{idioma.upper()}_{orient}")
    seq = ET.SubElement(proj, "sequence", format="r1", duration=t(total, fd), tcStart="0s", tcFormat="NDF",
                        audioLayout="stereo", audioRate="48k")
    spine = ET.SubElement(seq, "spine")
    escena_prev = None
    for item in linea:
        p = item["plano"]
        v = ET.SubElement(spine, "video", ref=ids[(p["id"], "img")], offset=t(item["inicio"], fd),
                          name=p["id"], start="0s", duration=t(item["frames"], fd))
        if item["audio"] and item["audio_frames"] > 0:
            ET.SubElement(v, "asset-clip", ref=ids[(p["id"], "aud")], lane="-1", offset="0s",
                          name=f"{p['id']}_{idioma}", start="0s", duration=t(item["audio_frames"], fd),
                          audioRole="dialogue")
        cam = p.get("camara", {})
        nota = " · ".join(x for x in [cam.get("encuadre"), cam.get("angulo"), cam.get("movimiento")] if x)
        if p.get("escena") != escena_prev:
            ET.SubElement(v, "marker", start="0s", duration=t(1, fd), value=f"ESCENA {p.get('escena', '')}",
                          note=nota)
            escena_prev = p.get("escena")
        elif cam.get("movimiento") and cam["movimiento"].lower() not in ("fijo", "estático", "estatico", "ninguno"):
            ET.SubElement(v, "marker", start="0s", duration=t(1, fd), value=f"{p['id']} · {cam['movimiento']}",
                          note=nota)
    ET.indent(raiz)
    return '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n' + ET.tostring(raiz, encoding="unicode") + "\n"


# --------------------------------------------------------------------------- SRT
def _lineas(texto: str, max_c: int) -> list[str]:
    lineas, linea = [], ""
    for pal in texto.split():
        if linea and len(linea) + 1 + len(pal) > max_c:
            lineas.append(linea)
            linea = pal
        else:
            linea = f"{linea} {pal}".strip()
    return lineas + ([linea] if linea else [])


def trozos(texto: str, max_c: int, max_l: int) -> list[str]:
    """Parte el texto en subtítulos de hasta max_l líneas de max_c caracteres.
    Corta primero por frases, luego por comas y sólo en último caso por palabras."""
    cabe = lambda s: len(_lineas(s, max_c)) <= max_l
    salida: list[str] = []

    def emitir(s):
        if s.strip():
            salida.append("\n".join(_lineas(s, max_c)))

    for frase in re.split(r"(?<=[.!?…:;])\s+|\s+(?=—)", texto.strip()):
        if cabe(frase):
            emitir(frase)
            continue
        actual = ""
        for parte in re.split(r"(?<=,)\s+", frase):
            candidato = f"{actual} {parte}".strip()
            if cabe(candidato):
                actual = candidato
                continue
            emitir(actual)
            actual = ""
            if cabe(parte):
                actual = parte
            else:
                ls = _lineas(parte, max_c)
                for k in range(0, len(ls), max_l):
                    emitir(" ".join(ls[k:k + max_l]))
        emitir(actual)
    return salida


def srt_tiempo(seg: float) -> str:
    ms = int(round(seg * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def srt(linea, fd, orient) -> str:
    c = config()["subtitulos"]
    max_c = c["max_caracteres_16x9"] if orient == "16x9" else c["max_caracteres_9x16"]
    cues = []
    for item in linea:
        inicio = float(item["inicio"] * fd)
        fin_plano = inicio + float(item["frames"] * fd)
        texto = item["texto"]
        partes = trozos(texto, max_c, c["max_lineas"])
        if not partes:
            continue
        ali = item["alineacion"]
        dur_voz = item["audio_seg"]
        exacto = ali and "".join(ali["caracteres"]) == texto
        pos, tiempos = 0, []
        for parte in partes:
            plano_txt = parte.replace("\n", " ")
            idx = texto.find(plano_txt, pos)
            if idx < 0:
                idx = pos
            fin_idx = idx + len(plano_txt) - 1
            if exacto:
                a, b = ali["inicios"][idx], ali["finales"][min(fin_idx, len(ali["finales"]) - 1)]
            else:
                a = dur_voz * idx / max(1, len(texto))
                b = dur_voz * (fin_idx + 1) / max(1, len(texto))
            tiempos.append([inicio + a, inicio + b + c["retencion_extra_seg"], parte])
            pos = fin_idx + 1
        for i, tt in enumerate(tiempos):
            siguiente = tiempos[i + 1][0] if i + 1 < len(tiempos) else fin_plano
            tt[1] = min(tt[1], siguiente - 0.04)
            tt[0] = max(tt[0], inicio)
            if i == 0:
                tt[0] = inicio
            cues.append(tt)
    return "\n".join(f"{i}\n{srt_tiempo(a)} --> {srt_tiempo(b)}\n{txt}\n" for i, (a, b, txt) in enumerate(cues, 1))


# --------------------------------------------------------------------------- narración completa
def pista_completa(linea, fd, destino: Path) -> bool:
    if not shutil.which("ffmpeg") or not all(i["audio"] for i in linea):
        return False
    entradas, filtros = [], []
    for k, item in enumerate(linea):
        entradas += ["-i", str(item["audio"])]
        dur = float(item["frames"] * fd)
        filtros.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=mono,apad,atrim=0:{dur:.4f}[a{k}]")
    concat = "".join(f"[a{k}]" for k in range(len(linea))) + f"concat=n={len(linea)}:v=0:a=1[out]"
    destino.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *entradas, "-filter_complex",
                        ";".join(filtros + [concat]), "-map", "[out]", "-c:a", "pcm_s16le", str(destino)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        aviso(f"ffmpeg no pudo crear la pista completa: {r.stderr[:300]}")
        return False
    return True


# --------------------------------------------------------------------------- documento final
def documento(sb, lineas_por_idioma, ep, cod, fd, serie) -> tuple[str, str]:
    principal = config()["idiomas"]["principal"]
    linea = lineas_por_idioma[principal]
    secundarios = {k: {i["plano"]["id"]: i for i in v} for k, v in lineas_por_idioma.items() if k != principal}
    total = float(sum(i["frames"] for i in linea) * fd)
    temporada_json = ep.parent.parent / "temporada.json"
    serie_tit = leer_json(serie / "serie.json").get("titulo", serie.name) if (serie / "serie.json").exists() else serie.name
    md = [f"# {serie_tit} — {cod}: {sb.get('titulo', '')}", "",
          f"- Duración ({principal.upper()}): **{tc(total)}** · Planos: **{len(linea)}** · FPS: {round(1/float(fd))}",
          f"- Formatos: 16:9 (YouTube) y 9:16 (TikTok) · Idiomas: {', '.join(lineas_por_idioma).upper()}", ""]
    escenas = {e["id"]: e for e in sb.get("escenas", [])}
    filas_html = []
    escena_prev = None
    for item in linea:
        p = item["plano"]
        if p.get("escena") != escena_prev:
            e = escenas.get(p.get("escena"), {})
            md += [f"## {p.get('escena', '')} · {e.get('titulo', '')}", ""]
            filas_html.append(f"<tr class='esc'><td colspan='3'>{html.escape(p.get('escena', ''))} · "
                              f"{html.escape(e.get('titulo', ''))}</td></tr>")
            escena_prev = p.get("escena")
        ini = float(item["inicio"] * fd)
        dur = float(item["frames"] * fd)
        cam = p.get("camara", {})
        camara = " · ".join(x for x in [cam.get("encuadre"), cam.get("angulo"), cam.get("lente"),
                                        cam.get("movimiento")] if x)
        img_h = f"../fotogramas/16x9/{cod}_{p['id']}.jpg"
        img_v = f"../fotogramas/9x16/{cod}_{p['id']}.jpg"
        md += [f"### {p['id']} — {tc(ini)} ({dur:.2f}s)", "", f"![{p['id']}]({img_h})", "",
               f"**Narrador ({principal.upper()}):** {item['texto']}", ""]
        textos_sec = ""
        for idioma, mapa in secundarios.items():
            ts = mapa.get(p["id"], {}).get("texto", "")
            md += [f"**Narrador ({idioma.upper()}):** {ts}", ""]
            textos_sec += f"<p class='sec'><b>{idioma.upper()}:</b> {html.escape(ts)}</p>"
        md += [f"*Cámara:* {camara}  ", f"*Visual:* {p.get('accion') or ''}", ""]
        filas_html.append(
            f"<tr><td class='img'><img src='{img_h}' loading='lazy'><img class='v' src='{img_v}' loading='lazy'></td>"
            f"<td><div class='id'>{p['id']} · {tc(ini)} · {dur:.2f}s</div><p>{html.escape(item['texto'])}</p>"
            f"{textos_sec}</td><td class='cam'>{html.escape(camara)}<br><i>{html.escape(p.get('accion') or '')}</i></td></tr>")
    titulo = html.escape(f"{cod} — {sb.get('titulo', '')}")
    pagina = f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{titulo}</title><style>
:root{{--bg:#fafaf7;--fg:#1d1d1b;--mut:#6b6b66;--lin:#e3e1da;--esc:#efece3}}
@media (prefers-color-scheme:dark){{:root{{--bg:#151513;--fg:#ecebe6;--mut:#9a9890;--lin:#2c2b28;--esc:#23221f}}}}
body{{background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif;margin:0;padding:24px 16px}}
h1{{font-size:22px;margin:0 0 4px}} .meta{{color:var(--mut);margin-bottom:20px}}
table{{border-collapse:collapse;width:100%}} td{{border-top:1px solid var(--lin);padding:10px;vertical-align:top}}
tr.esc td{{background:var(--esc);font-weight:600}} td.img{{width:340px;white-space:nowrap}}
td.img img{{width:240px;border-radius:4px}} td.img img.v{{width:72px;margin-left:8px}}
.id{{font:600 12px ui-monospace,monospace;color:var(--mut)}} .sec{{color:var(--mut)}} td.cam{{width:220px;color:var(--mut);font-size:13px}}
@media (max-width:760px){{td.img,td.cam{{display:block;width:auto}} tr{{display:block}} td{{display:block}}}}
</style></head><body><h1>{titulo}</h1>
<div class="meta">{html.escape(serie_tit)} · {tc(total)} · {len(linea)} planos</div>
<table>{''.join(filas_html)}</table></body></html>"""
    return "\n".join(md) + "\n", pagina


# --------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episodio")
    ap.add_argument("--serie")
    ap.add_argument("--sin-audio", action="store_true", help="estimar tiempos por palabras")
    ap.add_argument("--ruta-local", help="ruta donde está el repo en la máquina del editor")
    a = ap.parse_args()

    c = config()
    serie = dir_serie(a.serie)
    ep = dir_episodio(a.episodio, a.serie)
    cod = a.episodio.upper()
    sb = storyboard(ep)
    fd = fps_fraccion(c["video"]["fps"])
    ruta_local = a.ruta_local or c["entrega"].get("ruta_local_repo")
    salida = ep / "entrega"
    salida.mkdir(exist_ok=True)
    idiomas = [c["idiomas"]["principal"]] + c["idiomas"]["secundarios"]

    lineas = {}
    for idioma in idiomas:
        if not any(p.get(f"texto_{idioma}") for p in sb["planos"]):
            aviso(f"No hay texto en '{idioma}'; se omite ese idioma")
            continue
        linea = calcular_linea(sb, ep, idioma, a.sin_audio, fd)
        lineas[idioma] = linea
        for orient in ("16x9", "9x16"):
            base = f"{cod}_{idioma.upper()}_{orient}"
            (salida / f"{base}.fcpxml").write_text(fcpxml(linea, ep, cod, idioma, orient, fd, ruta_local),
                                                   encoding="utf-8")
            (salida / f"{base}.srt").write_text(srt(linea, fd, orient), encoding="utf-8")
        if not a.sin_audio and pista_completa(linea, fd, salida / f"{cod}_narracion_{idioma.upper()}.wav"):
            ok(f"Pista completa {idioma.upper()}")
        total = float(sum(i["frames"] for i in linea) * fd)
        ok(f"[{idioma.upper()}] {len(linea)} planos · {tc(total)}")
    if not lineas:
        error("No hay textos en el storyboard.")

    principal = idiomas[0]
    with open(salida / f"{cod}_planos.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        cab = ["plano", "escena", "inicio", "duracion_seg", "fotograma_16x9", "fotograma_9x16"]
        cab += [f"texto_{i}" for i in lineas] + ["encuadre", "angulo", "lente", "movimiento", "personajes", "locacion"]
        w.writerow(cab)
        mapas = {i: {x["plano"]["id"]: x for x in l} for i, l in lineas.items()}
        for item in lineas[principal]:
            p = item["plano"]
            cam = p.get("camara", {})
            w.writerow([p["id"], p.get("escena"), tc(float(item["inicio"] * fd)), f"{float(item['frames'] * fd):.3f}",
                        f"{cod}_{p['id']}.jpg", f"{cod}_{p['id']}.jpg"] +
                       [mapas[i][p["id"]]["texto"] for i in lineas] +
                       [cam.get("encuadre"), cam.get("angulo"), cam.get("lente"), cam.get("movimiento"),
                        ", ".join(p.get("personajes_en_plano", [])), p.get("locacion")])
    md, pagina = documento(sb, lineas, ep, cod, fd, serie)
    (salida / f"{cod}_documento_final.md").write_text(md, encoding="utf-8")
    (salida / f"{cod}_documento_final.html").write_text(pagina, encoding="utf-8")
    plantilla = RAIZ / "plantillas" / "LEEME_DAVINCI.md"
    if plantilla.exists():
        (salida / "LEEME_DAVINCI.md").write_text(plantilla.read_text(encoding="utf-8").replace("{COD}", cod),
                                                 encoding="utf-8")
    if not ruta_local:
        aviso("Sin 'ruta_local_repo': las rutas del FCPXML apuntan a esta máquina. En Resolve usa "
              "'Relink' (ver LEEME_DAVINCI.md) o define entrega.ruta_local_repo en estudio.json.")
    ok(f"Entrega lista en {rel(salida)}")


if __name__ == "__main__":
    main()
