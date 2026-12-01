"""Cliente mínimo de ElevenLabs (texto a voz con marcas de tiempo y clonación de voz)."""
from __future__ import annotations

import base64
import shutil
import subprocess
from pathlib import Path

from comun import clave, config, error, post_con_reintentos

BASE = "https://api.elevenlabs.io/v1"


def _cabeceras(json_ct: bool = True) -> dict:
    h = {"xi-api-key": clave(["ELEVENLABS_API_KEY", "XI_API_KEY"], "ElevenLabs")}
    if json_ct:
        h["Content-Type"] = "application/json"
    return h


def tts(texto: str, voice_id: str, destino: Path, *, modelo: str | None = None, ajustes: dict | None = None,
        texto_previo: str | None = None, texto_siguiente: str | None = None) -> dict:
    """Sintetiza `texto` en `destino` (mp3). Devuelve la alineación por caracteres."""
    c = config()["voz"]
    modelo = modelo or c["modelo"]
    cuerpo = {"text": texto, "model_id": modelo}
    if ajustes:
        cuerpo["voice_settings"] = ajustes
    if c.get("usar_contexto_vecino", True) and "v3" not in modelo:
        if texto_previo:
            cuerpo["previous_text"] = texto_previo
        if texto_siguiente:
            cuerpo["next_text"] = texto_siguiente
    r = post_con_reintentos(f"{BASE}/text-to-speech/{voice_id}/with-timestamps",
                            params={"output_format": c.get("formato", "mp3_44100_128")},
                            headers=_cabeceras(), json=cuerpo, reintentos=c.get("reintentos", 4))
    if r.status_code != 200:
        raise RuntimeError(f"ElevenLabs HTTP {r.status_code}: {r.text[:500]}")
    d = r.json()
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(base64.b64decode(d["audio_base64"]))
    a = d.get("alignment") or d.get("normalized_alignment") or {}
    return {"caracteres": a.get("characters", []),
            "inicios": a.get("character_start_times_seconds", []),
            "finales": a.get("character_end_times_seconds", [])}


def clonar(nombre: str, muestras: list[Path], descripcion: str = "") -> str:
    """Clonación instantánea a partir de una o más muestras de audio. Devuelve el voice_id."""
    archivos = [("files", (m.name, m.read_bytes())) for m in muestras]
    r = post_con_reintentos(f"{BASE}/voices/add", headers=_cabeceras(json_ct=False),
                            data={"name": nombre, "description": descripcion,
                                  "remove_background_noise": "true"},
                            files=archivos)
    if r.status_code != 200:
        error(f"No se pudo clonar la voz: HTTP {r.status_code}: {r.text[:500]}")
    return r.json()["voice_id"]


def duracion(ruta: Path, alineacion: dict | None = None) -> float:
    """Duración real del audio: mutagen → ffprobe → último carácter alineado."""
    try:
        from mutagen.mp3 import MP3  # type: ignore
        return float(MP3(ruta).info.length)
    except Exception:  # noqa: BLE001
        pass
    if shutil.which("ffprobe"):
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                              "default=nw=1:nk=1", str(ruta)], capture_output=True, text=True)
        try:
            return float(out.stdout.strip())
        except ValueError:
            pass
    if alineacion and alineacion.get("finales"):
        return float(alineacion["finales"][-1]) + 0.1
    raise RuntimeError(f"No se pudo medir la duración de {ruta}")
