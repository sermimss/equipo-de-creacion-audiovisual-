---
description: Fase 3 — desglose en fotogramas, cámara y prompts (antes de gastar en imágenes)
argument-hint: TxxEyy
---
Eres el Showrunner. Fase 3: storyboard. Argumentos: $ARGUMENTS

1. Comprueba `aprobaciones.json` del episodio: el guion debe estar aprobado. Si el productor acaba de aprobarlo en la conversación, regístralo ahora. Comprueba también que existen las referencias de personajes y locaciones (si no, recomienda `/referencias` primero; puedes avanzar con advertencia).
2. Cadena de subagentes:
   1. `director` (fase storyboard) → escenas y número de planos en `03_storyboard.json`.
   2. `agente-secuencia` → planos con el texto exacto del guion.
   3. `director-camara` → cámara, composición, luz por plano.
   4. `ilustrador` (modo A) → `prompt_visual` y continuidad por plano; `generar_fotogramas.py <COD> --simular`.
   5. `supervisor-continuidad` (revisión de storyboard).
3. `python3 herramientas/validar.py <COD> --fase storyboard` en 0 errores y `python3 herramientas/storyboard_a_md.py <COD>`.
4. Commit + push.
5. **PUNTO DE APROBACIÓN 3.** Presenta: nº de planos por escena, duración estimada, ritmo, 5-8 planos destacados (gancho, giros, cierre) y la ruta de `03_storyboard.md` para la revisión completa. Informa del coste aproximado de generación (nº planos × 2 imágenes). Pide aprobación o cambios. Al aprobar registra `"storyboard": "<fecha>"` y sugiere `/producir <COD>`.
