# Cómo montar {COD} en DaVinci Resolve

## Qué hay en esta carpeta
| Archivo | Para qué |
|---|---|
| `{COD}_ES_16x9.fcpxml` | Línea de tiempo YouTube en español (imágenes + voz por plano + marcadores de cámara) |
| `{COD}_ES_9x16.fcpxml` | Línea de tiempo TikTok/Reels/Shorts en español |
| `{COD}_EN_16x9.fcpxml` / `{COD}_EN_9x16.fcpxml` | Lo mismo en inglés (mismas imágenes, tiempos de la voz en inglés) |
| `{COD}_ES_16x9.srt`, `{COD}_ES_9x16.srt`, `{COD}_EN_…srt` | Subtítulos sincronizados (el 9x16 tiene líneas más cortas) |
| `{COD}_narracion_ES.wav` / `_EN.wav` | Narración completa en una sola pista (alternativa a los clips por plano) |
| `{COD}_documento_final.html` / `.md` | Guion final con cada fotograma, tiempos y notas de cámara |
| `{COD}_planos.csv` | Lista de planos con tiempos (abre en Excel/Sheets) |

Las imágenes están en `../fotogramas/16x9` y `../fotogramas/9x16`; la voz en `../audio/es` y `../audio/en`.

## Paso a paso
1. Ten el repositorio actualizado en tu computadora (`git pull` o GitHub Desktop).
2. En Resolve crea un proyecto. En **Project Settings ▸ Master Settings** pon la resolución:
   1920×1080 para 16x9, o 1080×1920 para 9x16, y **24 fps**. Hazlo **antes** de importar.
3. **File ▸ Import ▸ Timeline…** y elige el `.fcpxml`.
   En el diálogo deja marcado *Automatically import source clips into media pool*.
4. Si los clips aparecen en rojo (offline): en el Media Pool selecciónalos todos ▸ clic derecho ▸
   **Relink Selected Clips…** ▸ elige la carpeta del episodio (la que contiene `fotogramas/` y `audio/`).
   Para evitar este paso, define `entrega.ruta_local_repo` en `estudio.json` con la ruta del repo en tu equipo
   y vuelve a exportar.
5. Subtítulos: **File ▸ Import ▸ Subtitle…** con el `.srt`, arrástralo a la línea de tiempo
   (crea la pista de subtítulos automáticamente). Para TikTok usa el `_9x16.srt`.
6. Movimiento: los marcadores indican el movimiento de cámara sugerido para cada plano
   (p. ej. "zoom in lento"). Aplícalo con **Inspector ▸ Dynamic Zoom** o con keyframes de Zoom/Position.
7. Exporta desde **Deliver**: YouTube 1080p H.264/H.265; TikTok 1080×1920.

## Ajustes
- Cada imagen dura lo que su clip de voz + una pausa breve (más larga en los cambios de escena).
- Si mueves o recortas un plano, su clip de voz va pegado debajo (clip conectado) y se mueve con él.
