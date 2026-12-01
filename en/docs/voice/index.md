---
layout: default
title: Voice assistant and audible alerts
lang: en
nav_exclude: true
search_exclude: true
has_toc: false
permalink: /en/docs/voice/
---

# Voice assistant and audible alerts

<div class="adas-translation-note"><strong>English edition — initial release.</strong> This page is an English technical overview. The complete chapter, detailed equations, tables and source commentary remain available in Spanish. Shared figures, videos, code and embedded tools retain their original language. <a href="{{ '/docs/voz-alertas.html' | relative_url }}">Read the original Spanish page.</a></div>



A voice interface and pre-generated audible notifications complement driver input and visual/physical intervention.

## Command recognition

The local program records speech and uses Whisper through the Groq API for transcription. Command interpretation and mode management are explicit software logic; the speech model does not directly generate actuator commands.

## Driver interaction

The wake phrase and a physical steering-wheel button provide activation mechanisms. TCP messages and a mode manager connect the assistant to Simulink.

## Audible alerts

State transitions associated with approaching a sign, intervening and completing a maneuver trigger audio playback. The final inspected model has the lateral-alert input replaced by a constant zero; its audible coverage should not be overstated.


## Related resources

- [Voice assistant]({{ '/assets/arquitectura/python/asistente_voz_simulink2.py' | relative_url }})
- [Alert receiver]({{ '/assets/arquitectura/python/alertas_qcar_tcp.py' | relative_url }})
