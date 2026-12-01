# Productora Narrativa

Un equipo de agentes de IA (Claude Code) que trabaja como una productora audiovisual. Convierte la
premisa de una temporada en episodios narrados de 6-8 minutos para **YouTube (16:9)** y **TikTok (9:16)**:
guion final, fotogramas coherentes, voz del narrador en **español** (y versión en **inglés**) y una
línea de tiempo que se importa directamente en **DaVinci Resolve**.

## El equipo

```
                         PRODUCTOR (tú) ── aprueba en 3 puntos
                                │
                          SHOWRUNNER (Claude) ── guarda la Biblia de la serie, coordina, valida
                                │
 ┌───────────── FASE 1 · TEMPORADA ─────────────┐
 │ planeador-temporada → disenador-personajes →  │
 │ escenografo → director-arte → supervisor-     │──► APROBACIÓN 1 ──► /referencias  /voz
 │ continuidad                                   │
 └───────────────────────────────────────────────┘
 ┌───────────── FASE 2 · GUION (por episodio) ───┐
 │ guionista → estratega-viralidad → escritor-   │
 │ narrador → supervisor-continuidad → director  │──► APROBACIÓN 2
 └───────────────────────────────────────────────┘
 ┌───────────── FASE 3 · STORYBOARD ─────────────┐
 │ director → agente-secuencia → director-camara │
 │ → ilustrador (prompts) → supervisor-continuidad│──► APROBACIÓN 3
 └───────────────────────────────────────────────┘
 ┌───────────── FASE 4 · PRODUCCIÓN ─────────────┐
 │ ilustrador (imágenes) → supervisor-continuidad│
 │ (revisión visual) → adaptador-ingles →        │
 │ director-voz → montajista → supervisor-       │──► ENTREGA para DaVinci Resolve
 │ continuidad (actualiza el registro)           │
 └───────────────────────────────────────────────┘
```

| Agente | Función |
|---|---|
| **planeador-temporada** | Arco de temporada, sinopsis y ganchos de cada episodio |
| **disenador-personajes** | Fichas fijas: aspecto inmutable, vestuario, personalidad, cómo los imita el narrador |
| **escenografo** | Elige los mejores escenarios para cada historia y los fija para reutilizarlos |
| **director-arte** | Estilo visual, paleta, luz; aprueba las referencias |
| **guionista** | Estructura dramática y cambios a tu propuesta |
| **estratega-viralidad** | Gancho de 0-3 s, retención, momentos compartibles, títulos y miniaturas |
| **escritor-narrador** | El texto final que dice el narrador (única voz) |
| **director** | Visión del episodio, aprueba el guion, decide cuántos fotogramas hacen falta |
| **agente-secuencia** | Divide el guion en planos; cada frase con su imagen |
| **director-camara** | Encuadre, ángulo, lente, composición 16:9/9:16, luz y movimiento |
| **ilustrador** | Prompts y generación de imágenes con referencias fijas |
| **supervisor-continuidad** | Revisa texto e imágenes contra la biblia; lleva el registro de continuidad |
| **adaptador-ingles** | Versión en inglés plano por plano |
| **director-voz** | Voz sintética del narrador, pronunciación, imitaciones, locución |
| **montajista** | Paquete final para DaVinci Resolve y verificación |

## Cómo se usa (en Claude Code)

1. `/temporada` — das la premisa, número de episodios, títulos y estilo → **apruebas** la temporada.
2. `/referencias` — se generan cuadro de estilo, hojas de personaje y placas de locación → apruebas.
3. `/voz` — aportas una muestra de audio (o un voice_id de ElevenLabs) y un ejemplo de tono → apruebas la prueba.
4. Por cada episodio:
   - escribe tu primera versión (en el chat o en `00_propuesta.md`) y ejecuta `/guion T01E01` → **apruebas el guion**;
   - `/storyboard T01E01` → **apruebas el storyboard** (antes de gastar en imágenes);
   - `/producir T01E01` → recibes la entrega.
5. `/estudio` en cualquier momento: estado y siguiente paso.

Para pedir cambios basta con escribirlos en el chat: el Showrunner se los pasa al agente responsable.

## La entrega de cada episodio (`.../episodios/ENN/entrega/`)
- `TxxEyy_ES_16x9.fcpxml`, `TxxEyy_ES_9x16.fcpxml`, `TxxEyy_EN_16x9.fcpxml`, `TxxEyy_EN_9x16.fcpxml` — líneas de tiempo para Resolve.
- `.srt` por idioma y formato — subtítulos sincronizados con la voz.
- `TxxEyy_documento_final.html/.md` — guion final con cada fotograma, tiempos y notas de cámara.
- `TxxEyy_planos.csv`, pista de narración completa `.wav` y `LEEME_DAVINCI.md` (paso a paso de importación).

## Servicios y claves
| Servicio | Para qué | Variable |
|---|---|---|
| Google Gemini (modelo `gemini-3-pro-image-preview`, "Nano Banana Pro") | Imágenes con personajes coherentes (admite varias imágenes de referencia) | `GEMINI_API_KEY` |
| ElevenLabs | Voz del narrador (clonada desde tu muestra) en español e inglés, con marcas de tiempo para subtítulos | `ELEVENLABS_API_KEY` |

- **En sesiones de Claude Code en la nube:** las claves se guardan como secretos del entorno (el proxy las inyecta). No van en el repo.
- **En tu computadora:** copia `.env.example` a `.env` y rellénalo. `pip install -r requirements.txt`.
- Modelos, fps, pausas, subtítulos, etc. se ajustan en `estudio.json`. Para abaratar pruebas: `"usar_economico": true`.

**Coste aproximado por episodio** (precios de referencia de finales de 2025, verifica los actuales):
~90 planos × 2 formatos ≈ 180 imágenes → ~24 USD con el modelo Pro o ~7 USD con el económico; voz ≈ 13.000 caracteres (ES + EN).

## Coherencia de la serie
- `series/<slug>/biblia.md`, `personajes.json`, `locaciones.json`, `estilo.json`, `narrador.md` = la Biblia.
- `continuidad.md` = qué pasó en cada episodio y cómo están los personajes ahora.
- `referencias/` = imágenes ancla: todos los fotogramas se generan con ellas.
- `herramientas/validar.py` comprueba en cada fase: guion = storyboard palabra por palabra, ids de personajes y locaciones válidos, duración 6-8 min, imágenes y audios completos.

## Notas
- Cada episodio pesa ~100-150 MB (imágenes JPEG + audio). Una temporada larga puede acercarse a 1-2 GB en el repositorio.
- Más detalle técnico: `docs/esquemas.md` (formatos de datos) y `CLAUDE.md` (instrucciones del Showrunner).
