"""Cliente mínimo para generar imágenes con Gemini (Nano Banana / Nano Banana Pro) por REST.

Se usa REST directo (sin SDK) para que funcione igual en la nube y en la máquina local.
"""
from __future__ import annotations

import base64
import io
from pathlib import Path

from PIL import Image

from comun import aviso, clave, config, post_con_reintentos

URL = "https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"


def modelo_activo() -> str:
    c = config()["imagen"]
    return c["modelo_economico"] if c.get("usar_economico") else c["modelo"]


def _parte_imagen(ruta: Path, lado_max: int = 1536) -> dict:
    """Adjunta una imagen de referencia, reducida y en JPEG para no inflar la petición."""
    im = Image.open(ruta).convert("RGB")
    im.thumbnail((lado_max, lado_max))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    return {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(buf.getvalue()).decode()}}


def generar(prompt: str, referencias: list[Path], aspecto: str) -> Image.Image:
    """Genera una imagen. `aspecto` es '16:9', '9:16', '1:1', etc. Devuelve una PIL.Image."""
    c = config()["imagen"]
    modelo = modelo_activo()
    refs = [Path(r) for r in referencias if r and Path(r).exists()][: c.get("max_referencias", 10)]

    partes = []
    if refs:
        partes.append({"text": "Reference images (follow them for character identity, wardrobe, "
                               "location and art style):"})
        partes += [_parte_imagen(r) for r in refs]
    partes.append({"text": prompt})

    image_config = {"aspectRatio": aspecto}
    if c.get("tamano") and "2.5" not in modelo:
        image_config["imageSize"] = c["tamano"]

    cuerpo = {
        "contents": [{"role": "user", "parts": partes}],
        "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": image_config},
    }
    r = post_con_reintentos(
        URL.format(modelo=modelo),
        reintentos=c.get("reintentos", 4),
        headers={"x-goog-api-key": clave(["GEMINI_API_KEY", "GOOGLE_API_KEY"], "Gemini"),
                 "Content-Type": "application/json"},
        json=cuerpo,
    )
    if r.status_code != 200:
        raise RuntimeError(f"Gemini respondió HTTP {r.status_code}: {r.text[:600]}")
    datos = r.json()
    textos = []
    for cand in datos.get("candidates", []):
        for p in cand.get("content", {}).get("parts", []):
            inline = p.get("inlineData") or p.get("inline_data")
            if inline and inline.get("data"):
                return Image.open(io.BytesIO(base64.b64decode(inline["data"]))).convert("RGB")
            if p.get("text"):
                textos.append(p["text"])
    motivo = (datos.get("promptFeedback") or {}).get("blockReason") or \
        ", ".join(c.get("finishReason", "?") for c in datos.get("candidates", []))
    raise RuntimeError(f"Gemini no devolvió imagen (motivo: {motivo}). {' '.join(textos)[:400]}")


def ajustar(im: Image.Image, ancho: int, alto: int, foco_x: float = 0.5, foco_y: float = 0.5) -> Image.Image:
    """Escala para cubrir el cuadro y recorta alrededor del punto de foco (0-1)."""
    escala = max(ancho / im.width, alto / im.height)
    im = im.resize((round(im.width * escala), round(im.height * escala)), Image.LANCZOS)
    x = min(max(0, round(im.width * foco_x - ancho / 2)), im.width - ancho)
    y = min(max(0, round(im.height * foco_y - alto / 2)), im.height - alto)
    return im.crop((x, y, x + ancho, y + alto))


def guardar(im: Image.Image, destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    im.save(destino, "JPEG", quality=config()["imagen"].get("calidad_jpg", 92), optimize=True)
