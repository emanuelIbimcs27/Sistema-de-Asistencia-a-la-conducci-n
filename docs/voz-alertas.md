---
layout: default
title: Copiloto y alertas audibles
parent: Documentación
nav_order: 33
---

# Copiloto y alertas audibles

El conductor puede pedir un cambio de modo diciendo «Oye, copiloto, activa asistente» o pulsando el botón 4 del volante. Otro servicio anuncia lo que ocurre en la pista, por ejemplo la proximidad de un alto. Cada servicio tiene su propio protocolo TCP y su propio conjunto de audios.

## El asistente de voz

`asistente_voz_simulink2.py` captura audio mono a 16 kHz. Al arrancar mide el ruido ambiental para fijar el umbral de detección de voz. Procesa bloques de 30 ms y cierra una frase tras 0.8 s de silencio. Envía el fragmento en formato WAV a la API de Groq, que lo transcribe en español con `whisper-large-v3-turbo`. La palabra «copiloto» se busca en esa transcripción, por lo que la identificación de la palabra de activación también depende del servicio remoto.

Se puede decir la llamada y la orden en una misma frase. Si solo se dice «Oye, copiloto», el asistente responde «Te escucho» y da cuatro segundos para comenzar la orden. Python interpreta el texto transcrito mediante reglas y comunica la selección al modelo.

| Entrada | Comportamiento del script |
|---|---|
| «Activa asistente» después de la llamada | Selecciona modo 1 y confirma por voz. |
| «Desactiva asistente» con modo 1 activo | Regresa al modo 0 y devuelve el control al conductor. |
| Incremento del contador del botón 4 | Cambia de 0 a 1 o vuelve a 0 desde un modo activo. Procesa el cambio al recibir el pulso, aunque todavía se esté transcribiendo otra frase. |
| Solicitud de un modo ya activo | Mantiene el valor y reproduce una confirmación específica. |
| «Activa modo autónomo» después de la llamada | El protocolo del script admite el valor 2. Esta etiqueta de software, por sí sola, no acredita una función autónoma validada en la pista. |

El servidor recibe el contador acumulado por **18130** como un `double` little-endian. El primer valor fija la referencia. Envía `modo_manejo` por **18131** con el mismo tipo, al cambiar y aproximadamente cada 0.1 s. Una nueva conexión de Simulink al puerto de modo restablece el valor 0.

Las frases de confirmación se sintetizan con la voz mexicana `es-MX-DaliaNeural` y se guardan en `voces_cache/`. La clave del archivo depende del texto, la voz y la velocidad de lectura. El script reproduce la respuesta usando SoundFile y sounddevice. Tras hablar, vacía el audio capturado durante su propia respuesta.

## Las alertas que envía Simulink

`generar_audios(2).py` crea diez MP3 con `edge-tts` dentro de `audios/`, junto al script. Reutiliza los archivos existentes. `alertas_qcar_tcp(3).py` confirma que estén los diez, escucha en **18120** y reúne exactamente seis bytes por mensaje. Compara cada valor con su anterior y encola audios únicamente cuando cambia el estado.

| Byte, en orden de transmisión | Canal | Estado que genera audio |
|---|---|---|
| 1 | Alto | 1 anuncia el alto. 2 reproduce «Maniobra realizada». |
| 2 | Semáforo | 1 anuncia semáforo rojo. 2 reproduce la maniobra. |
| 3 | Ceda el paso | 1 anuncia el ceda. 2 reproduce la maniobra. |
| 4 | Glorieta | 1 anuncia la glorieta. 2 reproduce la maniobra. |
| 5 | Carril | 1 anuncia corrección, 2 invasión y 3 referencia temporalmente indisponible. |
| 6 | Velocidad | 1 anuncia 20 km/h y 2 anuncia 50 km/h. |

Para los primeros cuatro canales, los estados 0 y 3 son silenciosos. Por ejemplo, la transición del mensaje `[0,0,0,0,0,0]` a `[0,1,0,0,0,0]` reproduce el aviso de semáforo rojo una vez. Repetir el segundo mensaje conserva el silencio hasta la siguiente transición. Una cola de diez avisos los reproduce secuencialmente con pygame. Si se llena, se omite el aviso entrante. La frase «Se evitó una infracción» forma parte de la respuesta configurada para estado 2; la validación experimental de infracciones se calcula con los registros de las vueltas.

## Montaje de audio y verificación

1. En la PC que tendrá micrófono y bocinas, preparar los paquetes `numpy`, `sounddevice`, `soundfile`, `groq`, `edge-tts` y `pygame`. Configurar `GROQ_API_KEY` en el entorno local del proceso. Se requiere acceso a red para la transcripción y la generación inicial de audios.
2. Ejecutar los siguientes comandos en el directorio de los scripts. El generador termina al crear los MP3. Mantener el receptor de alertas y el asistente abiertos en terminales separadas.

   ```bash
   python "generar_audios(2).py"
   python "alertas_qcar_tcp(3).py"
   ```

   ```bash
   python asistente_voz_simulink2.py
   ```

3. Conectar desde Simulink a los tres puertos y observar el inicio en modo 0. En la prueba por botón, registrar el incremento en 18130, el nuevo valor en 18131 y la confirmación por bocinas. En la prueba por voz, registrar la frase reconocida y el cambio de modo. Para las alertas, asociar un cambio del vector de seis bytes con su MP3.

La evidencia más clara es un clip corto con audio original y una captura del mismo intervalo que muestre el contador del botón, el modo recibido y el vector de alertas. Esto permite identificar qué respuesta provino del conductor y cuál se originó en la lógica del ADAS.

En el SLX adjunto, el quinto canal de `alertas_voz` recibe una constante cero. El reproductor admite avisos de carril, aunque esa conexión guardada los mantiene en silencio.
