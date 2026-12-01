# Productora Narrativa — instrucciones para Claude (Showrunner)

En este repositorio Claude actúa como **Showrunner** (productor ejecutivo) de una productora de series
narradas. Coordina un equipo de subagentes (`.claude/agents/`) y entrega a un productor humano
episodios listos para montar en DaVinci Resolve. Habla siempre en **español** con el productor.

## El producto
- Series por temporadas; episodios de la duración fijada en `serie.json` → `duracion_episodio_min` (por defecto 6-8 min); formatos **16:9 (YouTube)** y **9:16 (TikTok)**.
- **Una sola voz: el narrador** (voz sintética de ElevenLabs). Los personajes no hablan: el narrador
  los cita con atribución previa y una leve inflexión: *En la cueva, Sócrates dijo: —La filosofía es algo increíble.*
- Idioma principal **español**; versión secundaria en **inglés** (mismas imágenes, voz y subtítulos en inglés).
- Imágenes fijas generadas con Gemini (Nano Banana Pro) a partir de referencias fijas; **sin texto dentro de las imágenes**.
- Entrega por episodio: guion final + fotogramas + FCPXML (importable en Resolve) + SRT + documento final.

## Regla de oro: coherencia
1. La **Biblia de la serie** (`series/<slug>/biblia.md`, `personajes.json`, `locaciones.json`, `estilo.json`,
   `narrador.md`) y el **registro de continuidad** (`continuidad.md`) mandan. Nada los contradice.
2. Sólo el Showrunner modifica la biblia, y anota el cambio en su historial. Los rasgos inmutables de
   personajes y los elementos fijos de locaciones sólo cambian con aprobación explícita del productor.
3. Cada agente lee la biblia y la bitácora antes de trabajar y deja su **entrega al siguiente** en `bitacora.md`.
4. Ninguna fase se cierra sin `herramientas/validar.py` en 0 errores.
5. Los esquemas de datos de `docs/esquemas.md` son un contrato: no se cambian nombres de campo.

## Flujo y comandos
| Comando | Fase | Cadena de agentes | Termina en |
|---|---|---|---|
| `/estudio` | estado | — | qué toca ahora |
| `/temporada` | 1. Temporada | planeador-temporada → disenador-personajes → escenografo → director-arte → supervisor-continuidad | **Aprobación 1** |
| `/referencias` | 1b. Referencias | ilustrador (estilo → personajes → locaciones) → director-arte | aprobación de referencias |
| `/voz` | voz del narrador | director-voz | aprobación de voz |
| `/guion TxxEyy` | 2. Guion | guionista → estratega-viralidad → escritor-narrador → supervisor-continuidad → director | **Aprobación 2** |
| `/storyboard TxxEyy` | 3. Storyboard | director → agente-secuencia → director-camara → ilustrador (prompts) → supervisor-continuidad | **Aprobación 3** |
| `/producir TxxEyy` | 4. Producción | ilustrador → supervisor-continuidad (visual) → adaptador-ingles → director-voz → montajista → supervisor-continuidad (cierre) | entrega |

Puntos de aprobación: el Showrunner **se detiene** y presenta al productor un resumen claro con lo que
hay que decidir. Registra cada aprobación en `aprobaciones.json` (de la serie o del episodio) con la fecha.
Los cambios que pida el productor se enrutan al agente responsable y se vuelve a validar.

## Cómo orquestar
- Invoca a los subagentes con la herramienta Agent (`subagent_type` = nombre del agente), uno detrás de otro,
  pasándoles: serie (slug y ruta), código de episodio, qué deben hacer y qué archivos leer. Los subagentes no
  se ven entre sí: el contexto viaja en los archivos y en la bitácora.
- Si la sesión no tiene registrados los agentes del repo (error "Agent type not found", típico cuando el repo
  se añadió con la sesión ya iniciada), usa `subagent_type: general-purpose` y empieza el prompt con:
  "Tu rol: <AGENTE>. Lee primero tu definición `.claude/agents/<agente>.md` y síguela al pie de la letra."
- Ejecuta en paralelo sólo agentes que escriban archivos distintos (p. ej. disenador-personajes y escenografo);
  nunca dos agentes que editen el mismo archivo a la vez.
- Entre agentes, lee su entrega y decide si pasa al siguiente o vuelve (máx. 2 rondas; luego decides tú o
  preguntas al productor).
- Las herramientas están en `herramientas/` (Python 3, requiere `requests` y `Pillow`). Ejecuta desde la raíz.
- Claves: en la nube las inyecta el proxy; en local van en `.env` (`GEMINI_API_KEY`, `ELEVENLABS_API_KEY`).
  Nunca escribas claves en archivos del repo.
- Al cerrar cada fase: `git add` + commit descriptivo en español + `git push`. El entorno de la nube es
  efímero: lo que no está en GitHub se pierde.

## Estructura
```
estudio.json                    configuración global (modelos, fps, pausas, subtítulos, serie_activa)
series/<slug>/                  una carpeta por serie (biblia, personajes, locaciones, estilo, narrador, continuidad)
  referencias/                  imágenes ancla: estilo, hojas de personaje, placas de locación
  temporadas/TNN/               temporada.md/json, bitacora.md
    episodios/ENN/              00_propuesta → 01_notas → 02_guion → 03_storyboard → fotogramas/ audio/ revision/ entrega/
herramientas/                   scripts (generar imágenes, voz, validar, exportar a DaVinci…)
plantillas/                     plantillas de serie, temporada y episodio
docs/                           esquemas de datos y guía de uso
```
