---
layout: default
title: "Copiloto y alertas audibles"
nav_order: 33
parent: "Documentación"
---

# Copiloto y alertas audibles
Existen dos servicios independientes: uno reconoce comandos para cambiar modo y otro reproduce mensajes de eventos del ADAS.
## Vista general del asistente
<figure class="q-evidence"><a href="{{ '/assets/capturas/08-asistente-conductor.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/08-asistente-conductor.png' | relative_url }}" alt="Captura 08 · Asistente del conductor"></a><figcaption><strong>Captura 08 · Asistente del conductor.</strong> Asistente de voz recibe modo_ctrl y genera modo_final; alertas_voz recibe edo_infra, alerta_semaforo, una constante 0 y estado_lim_vel. La entrada de carril aparece sustituida por 0, por lo que no se demuestra audio lateral en esta versión. Seleccionar para ampliar.</figcaption></figure>

## Asistente de voz
`asistente_voz_simulink2.py`: micrófono 16 kHz → detección de frase con umbral de ruido → Groq Whisper `whisper-large-v3-turbo` → interpretación local → envío de modo y confirmación TTS. Se activa con “oye copiloto”, espera hasta 4 s para la orden y reconoce activar/desactivar asistente y modo autónomo. El silencio de 0.8 s cierra la frase. Edge TTS genera voz `es-MX-DaliaNeural` a +10%, con caché.

| Modo de Python | Significado |
|---|---|
| 0 | Manual |
| 1 | Asistente |
| 2 | Autónomo, comando reconocido por software; no demuestra automatización autónoma |
El botón 4 del volante conmuta 0→1 o 1/2→0. Simulink envía contador acumulado de pulsos por 18130 y recibe modo por 18131 (un double little-endian, 8 bytes por mensaje). Python retransmite cada 0.1 s. El gestor en Simulink vuelve a 0 si el enlace deja de actualizarse durante 0.5 s. No guardar claves de Groq en el repositorio.
### Enlace de control de modo
<figure class="q-evidence"><a href="{{ '/assets/capturas/18-voz-tcp.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/18-voz-tcp.png' | relative_url }}" alt="Captura 18 · Comunicación del modo de manejo"></a><figcaption><strong>Captura 18 · Comunicación del modo de manejo.</strong> contar_pulsos convierte el botón en contador double y lo transmite por 18130. El cliente receptor 18131 obtiene modo_voz, state_asistente y new_asistente. GestorModoManejo integra estas señales y Ts para emitir modo_final y enlace_ok. Seleccionar para ampliar.</figcaption></figure>

## Alertas
`alertas_qcar_tcp.py` escucha 18120 y procesa seis bytes de estados por mensaje. Para las primeras cuatro posiciones (alto, semáforo, ceda, glorieta), transición a 1 dispara audio de alerta, a 2 `maniobra.mp3`, 0 y 3 silenciosos. Posición 5: estados de carril 1 asistencia, 2 invasión, 3 sin referencia. Posición 6: 1 velocidad 20, 2 velocidad 50. El SLX conecta una constante cero al puerto de entrada de carril de `alertas_voz`: verificar habilitación antes de afirmar que se oyen alertas laterales.

Pygame reproduce archivos de `audios/` con cola máxima de diez elementos, evita repetir estado y omite alerta si la cola se llena. `generar_audios.py` (no adjuntado) se describe por la función indicada por el equipo: generar los MP3 requeridos. No se verificó su motor TTS ni su código.

<figure><a href="{{ '/assets/adas-v2/voz.jpg' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/voz.jpg' | relative_url }}" alt="Validación del asistente, lámina 33"></a><figcaption>Validación del asistente, lámina 33 · Presentación final del proyecto. Seleccionar para ampliar.</figcaption></figure>

El resultado reportado de 45/62 comandos correctos (72.6%) y 7/62 acciones contrarias (11.3%) exige tratar la voz como interfaz auxiliar y verificar el botón físico. La mediana de 1.61 s y p95 de 2.31 s corresponden a la voz, no al lazo de control de 30 Hz.
