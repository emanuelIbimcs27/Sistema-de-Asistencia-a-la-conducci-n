---
layout: default
title: "Copiloto y alertas audibles"
nav_order: 33
parent: "Documentación"
---

<style>
.mod-hero{background:linear-gradient(125deg,#173842,#28616b);color:#fff;padding:1.35rem 1.55rem;border-radius:12px;margin:1rem 0 1.5rem}.mod-hero h1{color:#fff!important;margin:.25rem 0 .5rem}.mod-hero p{color:#e5f1f2;margin:.25rem 0}.mod-eq{overflow-x:auto;border-left:3px solid #82a9ad;background:#f5f9fa;color:#173c44;padding:.55rem .8rem;margin:.9rem 0;border-radius:4px}.arch-note,.arch-warn{padding:.8rem 1rem;border-left:3px solid #82a9ad;background:#eef5f5;margin:1rem 0;color:#173c44}.arch-warn{border-color:#bd8752;background:#fff6e8}.mod-steps{display:grid;gap:.5rem;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));margin:1rem 0}.mod-steps div{border:1px solid #c7dadd;background:#f4f9f9;border-radius:8px;padding:.7rem}.mod-steps strong{display:block;color:#28616b}
</style>
<script>
window.MathJax = window.MathJax || {tex:{inlineMath:[['\\(','\\)']],displayMath:[['\\[','\\]']]},options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']}};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>

<div class="mod-hero"><p class="q-kicker" style="color:#b8e0df">DOCUMENTACIÓN TÉCNICA · QCAR 1</p><h1>Copiloto y alertas audibles</h1><p>Reconocimiento de voz, gestión de modo, comunicación TCP y notificaciones acústicas.</p></div>

## Interacción, cambio de modo y actuadores

El botón 4 se detecta dentro de `volante` y el contador de pulsos se transmite como double por TCP 18130. El asistente Python decide el modo usando voz o botón, y publica un double por TCP 18131. `GestorModoManejo` comprueba estado TCP y datos nuevos; tras 0.5 s sin latido devuelve modo manual. Acepta valores 1 y 2 cuando el enlace es válido, pero los selectores finales no implementan una diferencia entre ambos: cualquier valor superior a 0.5 selecciona la asistencia. No se afirma autonomía plena.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/diagramas/modo-y-registro.svg' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/diagramas/modo-y-registro.svg' | relative_url }}" alt="Figura 19. Flujo de interacción y registro"></a><figcaption>Figura 19. Flujo de interacción y registro · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/08-asistente-conductor.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/08-asistente-conductor.png' | relative_url }}" alt="Figura 20. Asistente conductor y distribución de estados de alertas"></a><figcaption>Figura 20. Asistente conductor y distribución de estados de alertas · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/18-voz-tcp.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/18-voz-tcp.png' | relative_url }}" alt="Figura 21. Envío de pulsos, recepción de modo y validación del enlace"></a><figcaption>Figura 21. Envío de pulsos, recepción de modo y validación del enlace · Seleccionar para ampliar.</figcaption></figure>

Código: [contar_pulsos (.m)]({{ '/assets/arquitectura/matlab/contar_pulsos.m' | relative_url }}) · [GestorModoManejo (.m)]({{ '/assets/arquitectura/matlab/GestorModoManejo.m' | relative_url }}) · [asistente_voz_simulink2.py]({{ '/assets/arquitectura/python/asistente_voz_simulink2.py' | relative_url }}).

### Alertas audibles

`empaquetar_estado_rna` transforma modo y estado en un vector de tres uint8 (alto, ceda, glorieta). `alerta_semaforo_voz` genera 0 (silencio), 1 (rojo detectado) y 2 (intervención activa). El subsistema `alertas_voz` concatena seis estados en el orden alto, semáforo, ceda, glorieta, carril y velocidad; los envía por TCP 18120. Python reproduce audios cuando cambia un estado. En la versión actual, la entrada de carril está sustituida por una constante cero; las alertas de carril no se encuentran habilitadas en esta configuración. El empaquetador de señales produce estados 2 y 3, no una alerta preventiva de estado 1 por sí mismo.

Código: [empaquetar_estado_rna (.m)]({{ '/assets/arquitectura/matlab/empaquetar_estado_rna.m' | relative_url }}) · [alerta_semaforo_voz (.m)]({{ '/assets/arquitectura/matlab/alerta_semaforo_voz.m' | relative_url }}) · [alertas_qcar_tcp.py]({{ '/assets/arquitectura/python/alertas_qcar_tcp.py' | relative_url }}).

## Reconocimiento de voz y máquina de estados
El asistente usa `sounddevice` para capturar bloques de 30 ms a 16 kHz, calibración de ruido ambiente, detección de actividad por amplitud y un silencio de 0.8 s para cerrar frase. Las frases menores a 0.3 s se descartan y se limita a 8 s. Envía audio WAV al modelo `whisper-large-v3-turbo` mediante Groq y normaliza texto para identificar palabra de activación y comandos. Whisper realiza transcripción; el cambio de modo se decide con reglas de texto, no con un LLM generativo que maneje el vehículo.

| Estado | Acción |
|---|---|
| 0 manual | Conductor conserva mando |
| 1 asistente | Selectores admiten salida ADAS |
| 2 autónomo (nombre en programa) | Misma selección física que modo 1 en SLX |

La frase `oye copiloto` activa una ventana de 4 s para empezar a dar la orden; también puede recibir la orden en la misma frase. El botón 4 cambia manual↔asistido (desactiva si estaba en 1 o 2). Las respuestas se sintetizan mediante Edge TTS (`es-MX-DaliaNeural`, +10 %) y se almacenan en caché; requiere red para servicios externos. El heartbeat del modo se transmite cada 0.1 s. El gestor MATLAB aplica un timeout de 0.5 s y retorna manual si el enlace falla.

## Protocolo de alertas
La segunda aplicación Python usa pygame.mixer, una cola de hasta 10 mensajes y un hilo consumidor para reproducir MP3 sin bloquear la recepción TCP. Lee exactamente seis bytes por paquete; ignora estados repetidos. Si la cola se llena omite la nueva alerta.

| Posición | Campo | Interpretación del receptor |
|---:|---|---|
| 1 | alto | 1 aviso, 2 maniobra, 0/3 silencio |
| 2 | semáforo | 1 aviso, 2 maniobra, 0/3 silencio |
| 3 | ceda | 1 aviso, 2 maniobra, 0/3 silencio |
| 4 | glorieta | 1 aviso, 2 maniobra, 0/3 silencio |
| 5 | carril | 1 asistencia, 2 invasión, 3 sin referencia (entrada desconectada en v6) |
| 6 | velocidad | 1 límite 20, 2 límite 50 |

El servidor comprueba la existencia de audios al arrancar. Los MP3 y el script generador no están disponibles en los adjuntos de arquitectura. El empaquetador de señales no genera por sí solo un aviso preventivo 1; distinguir capacidad del receptor de señales efectivamente producidas.

## Ejecución y diagnóstico
```bash
pip install groq sounddevice soundfile numpy edge-tts pygame
python asistente_voz_simulink2.py
python alertas_qcar_tcp.py
```
Configurar `GROQ_API_KEY` en el entorno antes de iniciar. No publicarla. Comprobar micrófono, salida de audio, puertos 18130/18131/18120, cambios de estado y retorno manual al perder enlace. Ensayar primero con el coche inmovilizado. El video completo de integración se encuentra en la sección de evidencias del Reporte.

---
[Arquitectura general e inventario del SLX]({{ '/docs/arquitectura.html' | relative_url }}) · [Interfaces y código fuente]({{ '/docs/interfaces.html' | relative_url }})
