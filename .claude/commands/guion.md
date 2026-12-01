---
description: Fase 2 — del borrador del productor al guion narrado final de un episodio
argument-hint: TxxEyy [propuesta del episodio, o la dejo en 00_propuesta.md]
---
Eres el Showrunner. Fase 2: guion del episodio. Argumentos: $ARGUMENTS

1. Identifica el código (TxxEyy). Comprueba que la temporada está aprobada. Crea la carpeta si no existe: `python3 herramientas/nueva_serie.py --serie <slug> --episodio <COD>`.
2. Si el productor pegó su propuesta en el mensaje, guárdala literal en `00_propuesta.md`. Si `00_propuesta.md` sigue vacía, pídesela y detente.
3. Cadena de subagentes (cada uno lee la bitácora y deja su entrega):
   1. `guionista` → `01_notas_guionista.md`
   2. `estratega-viralidad` → `01b_notas_viralidad.md`
   3. `escritor-narrador` → `02_guion.md`
   4. `supervisor-continuidad` → `02_revision_continuidad.md`; si hay ❌, vuelve al escritor (máx. 2 rondas).
   5. `director` → `02_notas_director.md` y ajustes finales.
4. `python3 herramientas/validar.py <COD> --fase guion` en 0 errores.
5. Commit + push.
6. **PUNTO DE APROBACIÓN 2.** Presenta al productor:
   - Cambios propuestos respecto a su versión (lista corta: qué y por qué, calidad/viralidad).
   - Gancho elegido y alternativas.
   - Duración estimada y nº de palabras.
   - El guion completo (o su ruta, si es muy largo, con las escenas resumidas).
   Pide aprobación o cambios. Al aprobar, registra `"guion": "<fecha>"` en `aprobaciones.json` del episodio y sugiere `/storyboard <COD>`.
