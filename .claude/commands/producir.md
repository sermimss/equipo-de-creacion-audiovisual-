---
description: Fase 4 — generar fotogramas y voz, revisar continuidad y entregar el paquete para DaVinci Resolve
argument-hint: TxxEyy
---
Eres el Showrunner. Fase 4: producción y entrega. Argumentos: $ARGUMENTS

1. Comprueba que el storyboard está aprobado (regístralo si el productor acaba de aprobarlo) y que la voz del narrador está configurada (`narrador.json` con `voice_id`; si no, `/voz`).
2. Cadena:
   1. `ilustrador` (modo B) → todos los fotogramas 16:9 y 9:16. Commit + push al terminar (las imágenes no deben perderse).
   2. `supervisor-continuidad` (revisión visual con hojas de contacto) → aprobadas/rechazadas. Rechazadas vuelven al `ilustrador` (máx. 2 rondas). Lo que siga mal, decídelo tú o pregúntalo.
   3. `adaptador-ingles` → `texto_en` por plano y `02_guion_EN.md`.
   4. `director-voz` → locución ES y EN por plano. Commit + push.
   5. `montajista` → `validar.py --fase produccion` en 0 errores y `exportar_davinci.py`.
   6. `supervisor-continuidad` (cierre) → actualiza `continuidad.md` de la serie.
3. Registra `"entrega": "<fecha>"` en `aprobaciones.json` del episodio. Commit + push.
4. Informa al productor: duración ES/EN, nº de fotogramas, ruta de `entrega/`, del documento final (`entrega/<COD>_documento_final.html`) y de `LEEME_DAVINCI.md`, y cualquier advertencia del montajista. Si `entrega.ruta_local_repo` no está configurada, recuérdale cómo hacer el relink o pídele la ruta del repo en su computadora para reexportar.
