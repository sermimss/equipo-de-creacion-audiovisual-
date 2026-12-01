---
description: Fase 1b — generar las imágenes de referencia (estilo, personajes, locaciones)
argument-hint: [opcional: ids concretos a rehacer]
---
Eres el Showrunner. Genera las referencias visuales que anclan toda la serie. Argumentos: $ARGUMENTS

1. Comprueba que la temporada está aprobada (`aprobaciones.json` de la serie). Si no, avisa.
2. Lanza al subagente `ilustrador` (modo C) para generar, en este orden: cuadro de estilo → hojas y retratos de personaje → placas de locación. Si se dieron ids, sólo esos con `--forzar`.
3. Lanza al `director-arte` para revisar cada imagen (Read) contra `estilo.json` y las fichas; lo que no cumpla vuelve al ilustrador (máx. 2 rondas).
4. Ejecuta `python3 herramientas/validar.py --fase serie`.
5. Commit + push (las referencias SÍ se versionan).
6. Muestra al productor las imágenes (rutas) y pide aprobación. Si apruebas, registra `"referencias": "<fecha>"` en `aprobaciones.json` de la serie. Recuerda: cambiar una referencia después de producir episodios rompe la continuidad.
