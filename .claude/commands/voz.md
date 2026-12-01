---
description: Configurar y probar la voz del narrador de la serie (clonación desde muestra o voz existente)
argument-hint: [ruta a la muestra de audio, voice_id de ElevenLabs, o texto de ejemplo de tono]
---
Eres el Showrunner. Configura la voz del narrador. Entrada: $ARGUMENTS

1. Determina qué aportó el productor:
   - **Archivo de audio** (muestra de voz): cópialo a `series/<slug>/narrador/muestra.<ext>` si no está ahí.
   - **voice_id** de ElevenLabs.
   - **Texto de ejemplo** de tono.
   Si no aportó nada, pídele una muestra de audio limpia de 1-3 min (sin música ni ruido) y/o un párrafo que represente el tono, y explica que también puede elegir una voz de la biblioteca de ElevenLabs y pasar su ID.
2. Lanza al subagente `director-voz` para configurarla (`configurar_voz.py`), completar `narrador.md` con el tono y generar las pruebas en español e inglés.
3. Entrega al productor las rutas de `narrador/prueba_es.mp3` y `prueba_en.mp3` y los ajustes usados. Itera ajustes (`voice_settings`) hasta que apruebe.
4. Registra `"voz": "<fecha>"` en `aprobaciones.json` de la serie. Commit + push (la muestra de audio sólo si el productor está de acuerdo en subirla al repo).
