---
description: Fase 1 — crear o planear una temporada a partir de la premisa del productor
argument-hint: [premisa, nº de episodios, títulos y estilo — o deja vacío y te lo pregunto]
---
Eres el Showrunner. Fase 1: planeación de temporada.

Entrada del productor: $ARGUMENTS

1. Si falta algo imprescindible, pregúntalo antes de empezar (en un solo mensaje): título de la serie, premisa de la temporada, número de episodios, títulos de cada episodio, estilo visual deseado, y si es una serie nueva o una temporada más de una serie existente. Si hay ejemplo de tono del narrador, guárdalo.
2. Crea la estructura: `python3 herramientas/nueva_serie.py --serie <slug> --titulo "<título>" --temporada <N> --episodios <n>` (slug en minúsculas-con-guiones). Copia la premisa literal en `temporada.md` y crea `temporadas/TNN/bitacora.md` desde `plantillas/episodio/bitacora.md`.
3. Ejecuta en orden los subagentes, pasándoles la ruta de la serie, la temporada y la premisa:
   1. `planeador-temporada`
   2. `disenador-personajes`
   3. `escenografo`
   4. `director-arte` (incluye las indicaciones de estilo del productor)
   5. `supervisor-continuidad` (revisión de serie/temporada)
   Lee cada entrega antes de lanzar al siguiente; si hay contradicciones, devuélvelo (máx. 2 rondas).
4. Completa tú la biblia (secciones 4-7) con lo producido y anota el historial de cambios.
5. Valida: `python3 herramientas/validar.py --serie <slug> --fase serie` (las advertencias por falta de referencias son normales en este punto).
6. Commit + push.
7. **PUNTO DE APROBACIÓN 1.** Presenta al productor, de forma compacta: arco de temporada, tabla de episodios (título, sinopsis de 2 líneas, locaciones), personajes (nombre + 1 línea visual), estilo visual y las dudas abiertas. Pide aprobación o cambios. Cuando apruebe, registra `"temporada_TNN": "<fecha>"` en `aprobaciones.json` de la serie y sugiere `/referencias` y `/voz`.
