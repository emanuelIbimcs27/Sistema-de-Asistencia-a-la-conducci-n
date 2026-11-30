---
layout: default
title: Guía de capturas del modelo
parent: Documentación
nav_order: 70
---
# Guía de capturas del modelo

Una figura por decisión de ingeniería permite leer los cables sin perder la relación con el vehículo. Para la portada técnica basta el esquema de arquitectura. En el desarrollo conviene añadir los siguientes recortes obtenidos directamente del editor de Simulink. Los nombres corresponden al modelo entregado.

| Figura sugerida | Qué encuadrar en Simulink | Pie de figura sugerido |
|---|---|---|
| 1. Percepción RGB-D | En el nivel raíz, `OBJECT DETECTION`, `ADD DISTANCE` y las etiquetas de profundidad e intrínsecos. Añadir como segundo panel un ejemplo de cámara con caja, clase y distancia. | «La caja detectada en RGB se transforma en una región de profundidad para estimar la distancia al objeto». |
| 2. Predicción y maniobra | Los dos predictores activos, `MATLAB Function2`, `thr_rna` y `LimitadorVelocidad`. Mostrar `flag_sem` y `f_stop` al menos una vez. | «Las redes identifican el riesgo. El supervisor decide el pedal admisible y el limitador aplica la restricción de velocidad». |
| 3. Carril y bifurcación | `Mux4`, `GRAFO2`, `MATLAB Function6` y sus cinco salidas. Acompañar con el cruce real en el mapa y una flecha de rumbo. | «La pose VICON y el mapa permiten calcular error lateral, error de rumbo y peso de la corrección». |
| 4. Aplicación del mando | `Switch`, `Switch3`, `Switch1`, `Mux1`, `Mux7` y `basicQCarIO1`. Mantener legibles `modo_final` y los dos nombres de pedal. | «El modo selecciona los mandos que llegan a tracción, dirección y luz de paro». |
| 5. Localización | Panel A con `LIDAR Odometry`, `WHEEL Odometry` y entradas a `kalman pose`. Panel B con la superposición de las cuatro trayectorias y unidades en metros. | «El EKF compara incremento ICP y movimiento predicho en el mismo intervalo. VICON referencia la evaluación». |
| 6. Voz y alertas | Panel A con el botón y `Asistente de voz`. Panel B con `MATLAB Function1`, la etiqueta `alerta_semaforo` y el interior de `alertas_voz` hasta `Stream Client5`. | «El conductor solicita un modo por voz o botón. Los estados que produce Simulink disparan por separado las alertas audibles». |
| 7. Registro de un semáforo | `Mux3 → Host Disk2` y una gráfica de un mismo intervalo con `flag_sem`, `color_sem`, `Vel` y pedal aplicado. Identificar caso y vuelta. | «La secuencia temporal permite revisar cuándo se declaró riesgo, cuándo cambió la tracción y cómo respondió el vehículo». |

**Para exportar las figuras.** Acercar el editor hasta leer nombres y puertos, ajustar el encuadre al subsistema y conservar el bloque que produce la señal y el que la consume. Si una etiqueta From/Goto interrumpe la línea en pantalla, mantener visible el mismo nombre en ambos paneles. Para cada gráfica real anotar unidad, caso y vuelta. Colocar la imagen junto al párrafo que explica la decisión que se observa.

## Cómo identificar el registro correcto

En la copia guardada, `Mux3 → Host Disk2` está habilitado, y `guion1` vale 0. El bloque recibe 18 señales en este orden. El formato que guarda Host Disk puede añadir su propio tiempo al principio de la matriz.

| Canales del Mux3 | Contenido por orden de conexión |
|---|---|
| 1–5 | Tiempo interno, X VICON, Y VICON, orientación VICON y pulso de pose nueva |
| 6–10 | Velocidad, pedal del conductor, pedal aplicado, modo final y bandera de infracción de semáforo |
| 11–14 | Probabilidad de infracción, color detectado, distancia al semáforo y tipo de maniobra |
| 15–18 | Estado de maniobra, pedal del supervisor, alerta de semáforo y guion |

El modelo también conserva dos registros comentados. `Mux9 → Host Disk1` reúne 34 canales de evaluación de carril y señalamientos. `Mux2 → Host Disk` agrupa las detecciones aplanadas, la pose de rueda, la velocidad y el pedal del conductor para generar datos de entrenamiento. **El conversor `exportar_vuelta_csv.m` corresponde a esta última estructura**, con 74 a 77 filas en el MAT según la versión. Para presentar los 18 o 34 canales se debe aplicar su orden de evaluación correspondiente.

## Capturas que ya documentó el equipo

Estos recortes provienen de la lámina 34. Sus etiquetas reflejan la versión que se fotografió para la presentación. En particular, la captura de carril muestra una entrada con la etiqueta de pose del filtro. La conexión del archivo SLX adjunto se verificó siguiendo los cables desde `Mux4` hasta VICON. Conviene exportar una captura de esa conexión en la versión que se use para la defensa.

<figure><img src="{{ '/assets/figuras/rn-senales.jpg' | relative_url }}" alt="Bloque predictor de señalamientos con matriz, velocidad y pedal"><figcaption>Señalamientos. Las salidas identifican maniobras de alto, ceda y glorieta.</figcaption></figure>

<figure><img src="{{ '/assets/figuras/rn-semaforo.jpg' | relative_url }}" alt="Bloque predictor de semáforo"><figcaption>Semáforos. La bandera, la probabilidad, el color y la distancia permiten interpretar el disparo.</figcaption></figure>

<figure><img src="{{ '/assets/figuras/limitador.jpg' | relative_url }}" alt="Bloque que limita el acelerador según señal y velocidad"><figcaption>Velocidad. El límite reconocido y el acelerador permitido salen por puertos distintos.</figcaption></figure>

<figure><img src="{{ '/assets/figuras/carril.jpg' | relative_url }}" alt="Bloque de control lateral en la versión presentada"><figcaption>Carril. La pose y el mapa alimentan el cálculo de errores y la mezcla del mando.</figcaption></figure>

<figure><img src="{{ '/assets/figuras/alerta.jpg' | relative_url }}" alt="Bloques que traducen estados de maniobra a estados de audio"><figcaption>Alertas. La fase de semáforo tiene una salida propia antes del empaquetado TCP.</figcaption></figure>
