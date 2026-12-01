"""Utilidades compartidas por todas las herramientas de la productora."""
from __future__ import annotations

import json
import os
import re
import sys
import time
import unicodedata
from fractions import Fraction
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SERIES = RAIZ / "series"


# --------------------------------------------------------------------------- config / entorno
def cargar_env() -> None:
    """Carga un archivo .env opcional en la raíz (KEY=valor). No sobrescribe variables existentes."""
    env = RAIZ / ".env"
    if not env.exists():
        return
    for linea in env.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        k, v = linea.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def clave(nombres: list[str], servicio: str) -> str:
    """Devuelve la API key. En la nube de Claude Code el proxy inyecta la clave real,
    así que un valor de relleno funciona; en local hay que definirla en .env."""
    cargar_env()
    for n in nombres:
        if os.environ.get(n):
            return os.environ[n]
    aviso(f"No hay {nombres[0]} definida; se usa un valor de relleno (válido sólo si el "
          f"proxy de la nube inyecta la clave de {servicio}).")
    return "inyectada-por-proxy"


def config() -> dict:
    return leer_json(RAIZ / "estudio.json")


def leer_json(p: Path) -> dict:
    return json.loads(Path(p).read_text(encoding="utf-8"))


def escribir_json(p: Path, datos) -> None:
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- rutas
def dir_serie(slug: str | None = None) -> Path:
    slug = slug or config().get("serie_activa")
    if not slug:
        error("No hay serie activa. Usa --serie <slug> o define 'serie_activa' en estudio.json.")
    d = SERIES / slug
    if not d.exists():
        error(f"No existe la serie '{slug}' en {d}")
    return d


def parse_codigo(codigo: str) -> tuple[int, int]:
    m = re.fullmatch(r"[Tt](\d+)[Ee](\d+)", codigo.strip())
    if not m:
        error(f"Código de episodio inválido '{codigo}'. Formato: T01E03")
    return int(m.group(1)), int(m.group(2))


def codigo(t: int, e: int) -> str:
    return f"T{t:02d}E{e:02d}"


def dir_episodio(cod: str, slug: str | None = None) -> Path:
    t, e = parse_codigo(cod)
    return dir_serie(slug) / "temporadas" / f"T{t:02d}" / "episodios" / f"E{e:02d}"


def rel(p: Path) -> str:
    try:
        return str(Path(p).resolve().relative_to(RAIZ))
    except ValueError:
        return str(p)


# --------------------------------------------------------------------------- datos de la serie
def personajes(serie: Path) -> dict:
    p = serie / "personajes.json"
    return {x["id"]: x for x in leer_json(p).get("personajes", [])} if p.exists() else {}


def locaciones(serie: Path) -> dict:
    p = serie / "locaciones.json"
    return {x["id"]: x for x in leer_json(p).get("locaciones", [])} if p.exists() else {}


def estilo(serie: Path) -> dict:
    p = serie / "estilo.json"
    return leer_json(p) if p.exists() else {}


def storyboard(ep: Path) -> dict:
    p = ep / "03_storyboard.json"
    if not p.exists():
        error(f"No existe {rel(p)}. Primero corre la fase de storyboard.")
    return leer_json(p)


def guardar_storyboard(ep: Path, sb: dict) -> None:
    escribir_json(ep / "03_storyboard.json", sb)


# --------------------------------------------------------------------------- texto
def normalizar(texto: str) -> list[str]:
    """Secuencia de palabras normalizada para comparar guion vs storyboard."""
    t = unicodedata.normalize("NFC", texto).lower()
    t = re.sub(r"[—–\-«»“”\"'¿¡?!.,;:()\[\]…*_]", " ", t)
    return t.split()


def texto_narrado_de_guion(md: str) -> str:
    """Extrae del guion sólo lo que dice el narrador: sin títulos, sin comentarios HTML,
    sin líneas de nota que empiecen con '>' ni separadores."""
    md = re.sub(r"<!--.*?-->", " ", md, flags=re.S)
    lineas = []
    for l in md.splitlines():
        s = l.strip()
        if not s or s.startswith("#") or s.startswith(">") or re.fullmatch(r"[-*_]{3,}", s):
            continue
        lineas.append(s)
    return " ".join(lineas)


def contar_palabras(texto: str) -> int:
    return len(re.findall(r"\w+", texto))


def estimar_seg(texto: str, idioma: str = "es") -> float:
    pps = config()["idiomas"]["palabras_por_segundo"].get(idioma, 2.5)
    return round(contar_palabras(texto) / pps, 2)


# --------------------------------------------------------------------------- tiempo
def fps_fraccion(fps) -> Fraction:
    """Duración de un frame como fracción. Acepta 24, 25, 30, 23.976, 29.97."""
    tabla = {23.976: Fraction(1001, 24000), 29.97: Fraction(1001, 30000), 59.94: Fraction(1001, 60000)}
    for k, v in tabla.items():
        if abs(float(fps) - k) < 0.01:
            return v
    return Fraction(1, int(round(float(fps))))


def a_frames(seg: float, fd: Fraction) -> int:
    return max(1, round(Fraction(seg).limit_denominator(100000) / fd))


def tc(seg: float) -> str:
    h, r = divmod(seg, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"


# --------------------------------------------------------------------------- red
def post_con_reintentos(url, *, reintentos=4, **kw):
    import requests
    espera = 4
    for intento in range(1, reintentos + 1):
        try:
            r = requests.post(url, timeout=kw.pop("timeout", 300), **kw)
        except requests.RequestException as e:
            if intento == reintentos:
                raise
            aviso(f"Error de red ({e}); reintento {intento}/{reintentos} en {espera}s")
            time.sleep(espera)
            espera *= 2
            continue
        if r.status_code in (429, 500, 502, 503, 504) and intento < reintentos:
            aviso(f"HTTP {r.status_code}; reintento {intento}/{reintentos} en {espera}s")
            time.sleep(espera)
            espera *= 2
            continue
        return r
    return r


# --------------------------------------------------------------------------- mensajes
def aviso(msg: str) -> None:
    print(f"⚠  {msg}", file=sys.stderr)


def ok(msg: str) -> None:
    print(f"✔  {msg}")


def error(msg: str, codigo_salida: int = 1):
    print(f"✖  {msg}", file=sys.stderr)
    sys.exit(codigo_salida)
