---
layout: default
title: "Arquitectura en Simulink"
nav_order: 2
parent: "Documentación"
---

# Arquitectura en Simulink
<p class="q-kicker">Inspección estática del archivo QCar1_hardware_deteciones4(5).slx</p>
El modelo integra percepción RGB-D, odometría, estimación, predicción, mando humano, asistencia y registro. Se inspeccionaron el XML del modelo, los bloques de nivel superior, las conexiones y funciones MATLAB incrustadas; no se compiló ni ejecutó con QUARC.

<figure><a href="{{ '/assets/adas-v2/arquitectura.jpg' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/arquitectura.jpg' | relative_url }}" alt="Arquitectura conceptual de la presentación, lámina 25"></a><figcaption>Arquitectura conceptual de la presentación, lámina 25 · Presentación final del proyecto. Seleccionar para ampliar.</figcaption></figure>

## Flujo efectivo de control
<div class="q-note"><strong>Hallazgo:</strong> el cableado guardado conecta `x_VICON`, `y_VICON`, `theta_VICON` al Mux4 de `adas_carril`. El EKF se desarrolla en otra rama; no sustituye VICON en esa entrada. La captura 05 lo confirma. Esto contradice la descripción de VICON solo como juez de la lámina 35.</div>
![Flujo lógico derivado de conexiones verificadas]({{ '/assets/adas-v2/control.svg' | relative_url }})
*Diagrama propio basado en el SLX, no una captura literal.*

| Bloque de nivel superior | Entrada relevante | Salida / propósito |
|---|---|---|
| RGB / Depth | Cámara RGB-D | Imagen y profundidad |
| OBJECT DETECTION | RGB comprimido JPEG | inferencia 6×10 |
| ADD DISTANCE | inferencia, profundidad e intrínsecos | matrix_detection 7×10 |
| Red Neuronal Predictor Infracciónes Señalmientos | matrix_detection, Vel, throttle | f_stop, f_yield, f_round, prob, clase, distancia |
| red neuronal semaforos prediccion | matrix_detection, Vel, throttle | flag_sem, prob, color, distancia |
| MATLAB Function2 | flags, Vel, pedal, color | thr_rna, luz de paro, modo y estado |
| LimitadorVelocidad | thr_rna, Vel, detección, modo, reset | throttle_adas, límite, estado |
| MATLAB Function6 | steering, pose VICON, new_POSE, vel_count, marcha, MAPA_QCAR | steering_adas, estado, e_lat, e_psi, peso |
| volante | mando físico | giro, pedal, botones, luces, marcha |
| Asistente de voz | botón y TCP | modo_final |
| Switch / Switch1 / Switch3 | mando manual y ADAS, modo_final | selección de throttle / luces de paro / steering |
| basicQCarIO1 | mando final | interfaz física |
| LIDAR Odometry / WHEEL Odometry / VICON Odometry / kalman pose | sensores / datos TCP | poses y estimación |
| alertas_voz | estados de asistencia | mensajes TCP |
| Host Disk / Host Disk1 / Host Disk2 | señales de registro | archivos MAT |

El SLX contiene también `VISUAL ODOMETRY`, `MATLAB Function7` (`adas_conos`), `MATLAB Function3` (`adas_semaforo`) y una copia del predictor de semáforos. La presencia de un bloque no prueba que su salida controle el actuador: los selectores finales observados usan `throttle_adas`, `steering_adas` y `brakeLightsAdas`; se deben distinguir ramas de desarrollo o evaluación de la ruta activa.

## Temporización y mando físico
<figure class="q-evidence"><a href="{{ '/assets/capturas/14-tiempo.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/14-tiempo.png' | relative_url }}" alt="Captura 14 · Base temporal del modelo"></a><figcaption><strong>Captura 14 · Base temporal del modelo.</strong> El bloque Time genera time_simulation, una referencia temporal común para adquisición del volante, odometría y registros. La frecuencia nominal del modelo es 30 Hz; no equivale a la frecuencia efectiva de cada sensor o servicio. Seleccionar para ampliar.</figcaption></figure>
<figure class="q-evidence"><a href="{{ '/assets/capturas/15-qcar-io.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/15-qcar-io.png' | relative_url }}" alt="Captura 15 · Arbitraje y actuadores QCar"></a><figcaption><strong>Captura 15 · Arbitraje y actuadores QCar.</strong> Los tres Switch seleccionan throttle, steering y luz de freno manual o ADAS según modo_final > 0.5. Los Mux reúnen motorCmd y ocho indicadores; basicQCarIO1 devuelve corriente, voltaje, velocidad del motor y cuentas de encoder. El selector no distingue por sí solo modo 1 de modo 2. Seleccionar para ampliar.</figcaption></figure>

El esquema de control es un diagrama de síntesis. Las 20 capturas reales se distribuyen por subsistema; no se recibió una vista panorámica única de todo el modelo.

## Comunicaciones
El modelo y Python intercambian mensajes TCP. La frecuencia nominal del control es 30 Hz, pero los procesos de visión, voz e ICP tienen ritmos distintos. TCP conserva orden y entrega de bytes, no fronteras de mensajes; cada receptor debe reconstruir su paquete. Véase la página de interfaces.

<figure><a href="{{ '/assets/adas-v2/integracion.jpg' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/integracion.jpg' | relative_url }}" alt="Integración y arbitraje, lámina 34"></a><figcaption>Integración y arbitraje, lámina 34 · Presentación final del proyecto. Seleccionar para ampliar.</figcaption></figure>
