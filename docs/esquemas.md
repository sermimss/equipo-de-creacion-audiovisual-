# Esquemas de datos (contrato entre agentes y herramientas)

Todos los agentes escriben con estos formatos. Las herramientas de Python dependen de ellos:
**no cambies los nombres de campo**. Las descripciones visuales y los prompts van en **inglés**
(los generadores de imagen rinden mejor); los textos narrativos van en español (y `texto_en` en inglés).

Las rutas dentro de los JSON de la serie son **relativas a la carpeta de la serie**.

## personajes.json
```json
{
  "personajes": [
    {
      "id": "socrates",
      "nombre": "Sócrates",
      "nombre_en": "Socrates",
      "rol": "protagonista",
      "edad": "unos 60 años",
      "descripcion_visual": "Short, stocky Greek man around 60, bald crown with curly grey hair at the sides, thick curly grey beard, snub nose, wide-set bulging eyes, bushy eyebrows, sun-tanned skin, barefoot.",
      "vestuario": "Simple worn off-white wool himation draped over the left shoulder, no tunic underneath, no jewelry.",
      "rasgos_inmutables": ["snub nose", "grey curly beard", "barefoot", "off-white himation"],
      "paleta_personaje": "off-white, warm olive skin, grey",
      "personalidad": "irónico, paciente, curioso",
      "voz_imitada": "un poco más grave y pausada, con sonrisa en la voz",
      "voice_settings_imitacion": {"stability": 0.35, "style": 0.45},
      "referencias_usuario": [],
      "referencias": ["referencias/personajes/socrates_hoja.jpg", "referencias/personajes/socrates_retrato.jpg"]
    }
  ]
}
```
- `referencias` la rellena `generar_referencias.py` (la hoja va primero). `referencias_usuario` son imágenes que aporta el productor.
- `rasgos_inmutables` son la lista de comprobación del supervisor de continuidad.
- Campos opcionales (las herramientas no los leen, son para el equipo):
  - `tentativo`: `true` mientras el productor no confirme al personaje (y en locaciones/episodios, lo mismo).
  - `objeto_legado`: objeto que el invitado deja sobre la mesa (`{"nombre": "…", "descripcion_visual": "…en inglés…", "episodio": "T01E02"}`).
    No es rasgo inmutable: el personaje lo trae al llegar y luego queda en la mesa; su estado se sigue en `continuidad.md`.

## locaciones.json
```json
{
  "locaciones": [
    {
      "id": "cueva",
      "nombre": "La cueva de las sombras",
      "nombre_en": "The cave of shadows",
      "descripcion_visual": "Vast limestone cave, low fire near the back wall, rough stone floor, a narrow opening high on the right letting in a shaft of daylight.",
      "elementos_fijos": ["fire pit at back center", "shaft of light from upper right opening", "wet glistening walls"],
      "iluminacion": "warm firelight from below, cool blue daylight shaft",
      "funcion_dramatica": "lugar de la revelación",
      "referencias_usuario": [],
      "referencias": ["referencias/locaciones/cueva.jpg"]
    }
  ]
}
```

## estilo.json
```json
{
  "nombre": "Óleo cinematográfico",
  "prompt_base": "Cinematic digital oil painting, visible brush strokes, rich chiaroscuro, painterly but detailed faces, film grain, 35mm cinematic composition.",
  "paleta": "ochre, umber, deep teal shadows, warm gold highlights",
  "iluminacion": "motivated, high contrast, volumetric light",
  "textura": "canvas texture, soft grain",
  "prohibido": "text, letters, watermarks, logos, extra fingers, modern objects",
  "escena_muestra": "an ancient Greek agora at dusk with a crowd around a philosopher",
  "referencias": ["referencias/estilo/cuadro_estilo.jpg"]
}
```

## 02_guion.md (guion narrado)
- `## Escena N — Título` separa escenas (no se narra).
- Líneas que empiezan con `>` y los `<!-- comentarios -->` son notas: **no** se narran.
- Todo lo demás es exactamente lo que dirá el narrador.
- Diálogos siempre atribuidos por el narrador: `Entonces Sócrates dijo: —La filosofía es algo increíble.`

## 03_storyboard.json
```json
{
  "episodio": "T01E01",
  "titulo": "La cueva",
  "titulo_en": "The Cave",
  "duracion_objetivo_seg": 420,
  "escenas": [
    {"id": "S01", "titulo": "Gancho: la sombra", "locacion": "cueva", "momento": "noche",
     "resumen": "Una sombra gigante se proyecta…", "personajes": ["socrates"]}
  ],
  "planos": [
    {
      "id": "P001",
      "escena": "S01",
      "texto_es": "Nadie en Atenas sabía que aquella noche, en la cueva, una sombra iba a cambiarlo todo.",
      "texto_en": "No one in Athens knew that on that night, in the cave, a shadow would change everything.",
      "tts_es": null,
      "tts_en": null,
      "tipo": "narracion",
      "personaje_habla": null,
      "personajes_en_plano": [],
      "locacion": "cueva",
      "momento": "noche",
      "accion": "Una sombra humana enorme tiembla sobre la pared de la cueva a la luz del fuego.",
      "camara": {
        "encuadre": "plano general",
        "angulo": "contrapicado",
        "lente": "24mm",
        "movimiento": "zoom in lento",
        "composicion": "shadow fills the right two thirds, fire glow bottom left",
        "composicion_vertical": "shadow centered, fire glow at the bottom",
        "foco_vertical": 0.6
      },
      "iluminacion": "flickering firelight from below",
      "vestuario": {},
      "prompt_visual": "A gigantic trembling human shadow cast on a wet limestone cave wall by a low fire, embers floating, sense of awe and dread.",
      "continuidad": [],
      "referencias_extra": [],
      "duracion_minima": 0,
      "pausa_extra": 0,
      "estado_imagen": "pendiente",
      "notas_revision": ""
    }
  ]
}
```

| Campo | Lo escribe | Notas |
|---|---|---|
| `escenas`, `duracion_objetivo_seg` | director | |
| `id`, `escena`, `texto_es`, `tipo`, `personaje_habla`, `personajes_en_plano`, `locacion`, `momento`, `accion`, `duracion_minima`, `pausa_extra` | agente-secuencia | `texto_es` concatenado = guion exacto |
| `camara.*`, `iluminacion` | director-camara | `foco_vertical` 0-1 = posición horizontal del sujeto para el corte vertical |
| `prompt_visual`, `vestuario`, `continuidad`, `referencias_extra` | ilustrador | en inglés, sin pedir texto escrito |
| `texto_en` | adaptador-ingles | |
| `tts_es`, `tts_en` | director-voz | sólo si hace falta cambiar cómo se pronuncia; null = usar texto |
| `estado_imagen`, `notas_revision` | ilustrador / supervisor-continuidad | pendiente · generada · aprobada · rechazada |

## aprobaciones.json (serie y episodio)
```json
{"temporada_T01": "2026-12-01", "guion": "2026-12-03", "storyboard": "2026-12-04", "entrega": "2026-12-05"}
```
