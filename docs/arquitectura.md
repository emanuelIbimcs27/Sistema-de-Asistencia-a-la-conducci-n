---
layout: default
title: "Arquitectura en Simulink"
nav_order: 2
parent: "Documentación"
---

<style>
.arch-hero {background:linear-gradient(120deg,#183842,#285c65);color:#fff;padding:1.6rem 1.8rem;border-radius:14px;margin:1rem 0 1.5rem}.arch-hero h1{color:white!important;margin:.2rem 0 .6rem}.arch-hero p{margin:.35rem 0;color:#e6f2f2}.arch-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));gap:.7rem;margin:1rem 0 1.5rem}.arch-stat{border:1px solid #d6e2e5;border-radius:10px;padding:.85rem;background:#f5f9fa;color:#163a43}.arch-stat strong{display:block;font-size:1.55rem;color:#28616b}.arch-nav{display:flex;flex-wrap:wrap;gap:.5rem;margin:1rem 0}.arch-nav a{border:1px solid #c6d7da;padding:.45rem .75rem;border-radius:8px;text-decoration:none}.arch-note{border-left:4px solid #28616b;background:#f0f7f7;padding:.9rem 1rem;margin:1rem 0;color:#173c44}.arch-warn{border-left:4px solid #b16a26;background:#fff7e9;padding:.9rem 1rem;margin:1rem 0;color:#533617}.arch-code{font-size:.88rem}.arch-pair{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:1rem}.q-evidence img{max-width:100%;height:auto;display:block;margin:auto}.q-evidence{margin:1.4rem 0}.q-evidence figcaption{font-size:.83rem;line-height:1.45;color:#52636b}
</style>
<div class="arch-hero"><p class="q-kicker" style="color:#b8e0df">IMPLEMENTACIÓN · QCAR 1 · SIMULINK / QUARC</p><h1>Arquitectura en Simulink</h1><p>Integración de percepción, estimación de pose, predicción de infracciones, control compartido, interacción por voz y adquisición experimental.</p><p>Modelo analizado: QCar1_hardware_deteciones4(6).slx</p></div>

<div class="arch-grid"><div class="arch-stat"><strong>30 Hz</strong>Control nominal</div><div class="arch-stat"><strong>7 × 10</strong>Matriz de detección</div><div class="arch-stat"><strong>26</strong>Funciones MATLAB extraídas</div><div class="arch-stat"><strong>40</strong>Sistemas XML, incluido el raíz</div></div>

La arquitectura integra el vehículo QCar 1, los dispositivos de adquisición y varios servicios Python distribuidos en la red. Simulink ejecuta el ciclo de control y arbitra las órdenes del conductor y del ADAS. Los servicios externos calculan la detección visual, el ICP, la comparación de trayectorias y la interfaz de voz; no todos operan al ritmo nominal de 30 Hz. Las figuras de esta página son capturas reales del modelo proporcionadas por el equipo o diagramas propios reconstruidos a partir del cableado. No se utilizan láminas de la presentación.

<div class="arch-nav"><a href="#arquitectura-general">Arquitectura general</a><a href="#percepción-rgb-d">Percepción</a><a href="#localización-y-estimación">Localización</a><a href="#predicción-y-control-longitudinal">Control longitudinal</a><a href="#asistencia-lateral">Control lateral</a><a href="#biblioteca-de-código">Descargas</a></div>

## Arquitectura general

El modelo utiliza etiquetas `Goto` y `From` para conectar zonas gráficamente separadas. Por ello no basta con interpretar los cables visibles de una captura: se siguieron también sus etiquetas, las entradas de subsistemas y los parámetros guardados en el SLX. La trayectoria de mando activa se distingue de las ramas de estimación y evaluación.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/diagramas/arquitectura-general.svg' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/diagramas/arquitectura-general.svg' | relative_url }}" alt="Figura 1. Arquitectura funcional reconstruida a partir del SLX; las ramas convergen en el arbitraje y la interfaz física"></a><figcaption>Figura 1. Arquitectura funcional reconstruida a partir del SLX; las ramas convergen en el arbitraje y la interfaz física · Seleccionar para ampliar.</figcaption></figure>

**Lectura del diagrama:** RGB-D y volante alimentan los predictores; las banderas de infracción activan la lógica longitudinal; el PI añade la restricción de velocidad. El control lateral obtiene la referencia del mapa y la pose de VICON. El gestor de modo decide cuál conjunto de órdenes llega a los actuadores. La odometría fusionada se genera y se envía al comparador, pero no reemplaza la pose VICON que usa `adas_carril`.

| Capa | Elementos | Resultado |
|---|---|---|
| Adquisición | RGB, Depth, HIL, encoder, LiDAR, volante, VICON | Datos del entorno y del conductor |
| Percepción | OBJECT DETECTION, ADD DISTANCE | Detecciones con distancia |
| Estimación | Wheel, ICP, EKF | Poses y diagnósticos |
| Decisión | Dos RNA y gestor de maniobras | Riesgo y estado |
| Control | PI, Stanley modificado, selectores | Tracción, dirección y luces |
| Interacción y evaluación | Voz, TCP, Host Disk | Cambio de modo, alertas y registros |

### Temporización y ejecución

El solver configurado es `ode3`, de paso fijo `1/30 s`, con tiempo de parada `inf`. `Time2` publica `time_simulation`. La temporización de captura y las transferencias TCP dependen también de la disponibilidad de datos; una iteración de control no implica una imagen o un escaneo nuevo. El callback `InitFcn` comprueba puertos con `netstat` e inicia los servicios Python necesarios en Windows. Las rutas locales deben adaptarse a cada equipo.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/14-tiempo.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/14-tiempo.png' | relative_url }}" alt="Figura 2. Bloque Time y etiqueta time_simulation"></a><figcaption>Figura 2. Bloque Time y etiqueta time_simulation · Seleccionar para ampliar.</figcaption></figure>

Código: [InitFcn original (.m)]({{ '/assets/arquitectura/matlab/InitFcn_original.m' | relative_url }}). La clave de Groq se obtiene del registro de Windows; no es necesario escribirla en el código publicado.

## Interfaz del conductor

El subsistema `volante` contiene `Host Initialize`, `Host Game Controller`, `adaptador_qcar` y `detectar_boton4`. Convierte las señales del controlador de juego en órdenes de giro, acelerador, luces, marcha y modo. El adaptador aplica zona muerta de 0.03, inversión configurable, saturación de giro de ±0.5 rad y tracción de ±0.20. La marcha se selecciona con botones, y las direccionales parpadean con periodo de 0.7 s.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/03-volante.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/03-volante.png' | relative_url }}" alt="Figura 3. Señales publicadas por el volante físico"></a><figcaption>Figura 3. Señales publicadas por el volante físico · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/16-volante-interno.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/16-volante-interno.png' | relative_url }}" alt="Figura 4. Interior del subsistema de adquisición y adaptación del mando"></a><figcaption>Figura 4. Interior del subsistema de adquisición y adaptación del mando · Seleccionar para ampliar.</figcaption></figure>

| Botón | Acción definida en adaptador_qcar |
|---|---|
| 1 | Apagar indicadores |
| 2 | Faros |
| 4 | Solicitud de cambio de modo (función separada) |
| 5 / 6 | Direccionales izquierda / derecha |
| 7 / 8 | Reversa / avance |
| 9 | Intermitentes |

Funciones: [adaptador_qcar (.m)]({{ '/assets/arquitectura/matlab/adaptador_qcar.m' | relative_url }}) · [detectar_boton4 (.m)]({{ '/assets/arquitectura/matlab/detectar_boton4.m' | relative_url }}).

## Percepción RGB-D

### Captura y detección

Los bloques `Video3D Initialize`, `RGB`, `Depth` y `Video3D Extrinsics` adquieren imagen, profundidad en metros, parámetros intrínsecos y extrínsecos. Aunque la anotación de la captura indica 1280 × 720, los parámetros guardados de ambos bloques RGB y Depth en la versión (6) son **640 × 480**. La frecuencia solicitada es 30 Hz. `OBJECT  DETECTION` comprime el RGB en JPEG y envía los bytes por TCP 18006. El servidor externo realiza inferencia ONNX y devuelve hasta diez objetos por TCP 18007. `Reshape1` reconstruye las seis variables de cada detección.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/01-rgb-depth.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/01-rgb-depth.png' | relative_url }}" alt="Figura 5. Adquisición RGB-D y parámetros de cámara"></a><figcaption>Figura 5. Adquisición RGB-D y parámetros de cámara · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/02-deteccion-distancia.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/02-deteccion-distancia.png' | relative_url }}" alt="Figura 6. Detección visual y cálculo de distancia mediante ADD DISTANCE"></a><figcaption>Figura 6. Detección visual y cálculo de distancia mediante ADD DISTANCE · Seleccionar para ampliar.</figcaption></figure>

### Función addDepth

`addDepth(detections, depth, Kc, Kd)` recibe las detecciones y la imagen de profundidad, proyecta una región interior de cada caja a partir de intrínsecos, excluye bordes y píxeles inválidos y utiliza un histograma de distancias para seleccionar una estimación robusta. Para conos incluye una alternativa geométrica basada en el ancho de la caja. Es una aproximación: la entrada de extrínsecos no está conectada a esta función.

| Fila | Contenido |
|---:|---|
| 1 | ID de clase |
| 2 | Confianza |
| 3–6 | x1, y1, x2, y2 (píxeles) |
| 7 | Distancia (m) |

La matriz es `single` de 7 × 10. En la distancia, 0 corresponde a columna vacía, −1 a dato no disponible y 99 a fuera de rango. El rango confiable configurado es 0.15–4 m. Un ID 0 sí puede representar una clase válida, por lo que debe comprobarse la confianza.

Código: [addDepth (.m)]({{ '/assets/arquitectura/matlab/addDepth.m' | relative_url }}) · [servidor_qcar_best2_jpeg.py]({{ '/assets/arquitectura/python/servidor_qcar_best2_jpeg.py' | relative_url }}).

## Localización y estimación

El proyecto desarrolla tres fuentes de trayectoria y una rama de fusión; VICON aporta una referencia externa y también se utiliza directamente en el control de carril. La odometría visual aparece en el SLX, pero está comentada. No se considera parte de la ruta activa.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/diagramas/localizacion.svg' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/diagramas/localizacion.svg' | relative_url }}" alt="Figura 7. Relación entre la odometría por rueda y giroscopio, ICP, EKF, VICON y el control lateral"></a><figcaption>Figura 7. Relación entre la odometría por rueda y giroscopio, ICP, EKF, VICON y el control lateral · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/10-pose-estimation.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/10-pose-estimation.png' | relative_url }}" alt="Figura 8. Subsistemas de estimación de pose; la rama Visual Odometry aparece deshabilitada"></a><figcaption>Figura 8. Subsistemas de estimación de pose; la rama Visual Odometry aparece deshabilitada · Seleccionar para ampliar.</figcaption></figure>

### IMU y odometría por encoder

El bloque HIL Read adquiere giroscopio, acelerómetro y magnetómetro. `corregir_imu` aplica el sesgo del giroscopio y la calibración del magnetómetro; `estimar_yaw` integra la componente angular `wz` con Ts fijo. La rama Wheel recibe las cuentas del encoder desenvueltas, `wz_IMU`, tiempo y reset. `odometria_encoder_gyro` convierte el incremento de cuentas a distancia usando 720 × 4 cuentas por revolución, relación de engranajes `(13×19)/(70×37)` y radio de rueda 0.033 m. La función estima el sesgo del gyro cuando detecta reposo y utiliza el tiempo medido entre muestras. La pose sigue la convención θ=0 hacia +Y, positivo a la izquierda.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/09-imu.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/09-imu.png' | relative_url }}" alt="Figura 9. Publicación de yaw_IMU y wz_IMU"></a><figcaption>Figura 9. Publicación de yaw_IMU y wz_IMU · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/17-imu-interno.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/17-imu-interno.png' | relative_url }}" alt="Figura 10. Corrección de mediciones e integración de yaw"></a><figcaption>Figura 10. Corrección de mediciones e integración de yaw · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/20-wheel-interno.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/20-wheel-interno.png' | relative_url }}" alt="Figura 11. Función de odometría por encoder y giroscopio"></a><figcaption>Figura 11. Función de odometría por encoder y giroscopio · Seleccionar para ampliar.</figcaption></figure>

En esta convención el avance planar de longitud ds se representa mediante `dx = -ds·sin(θ)` y `dy = ds·cos(θ)`. La integración considera el giro durante el intervalo. Las salidas `ds` y `dth` permiten observar el movimiento incremental.

Código: [corregir_imu (.m)]({{ '/assets/arquitectura/matlab/corregir_imu.m' | relative_url }}) · [estimar_yaw (.m)]({{ '/assets/arquitectura/matlab/estimar_yaw.m' | relative_url }}) · [odometria_encoder_gyro (.m)]({{ '/assets/arquitectura/matlab/odometria_encoder_gyro.m' | relative_url }}).

### LiDAR e ICP

`Ranging Sensor` adquiere 360 mediciones por escaneo. La MATLAB Function `fcn` serializa distancia, ángulo y calidad en tres arreglos float32; agrega una cabecera ASCII `LICP`, un número de secuencia y la cantidad de puntos. El tamaño total es 4332 bytes (12 + 3 × 360 × 4). Se transmite por TCP 18020 a `lidar_odometry.py`. El servidor filtra puntos, calcula correspondencias point-to-line y aplica una pérdida Huber para limitar la influencia de valores atípicos. Su salida relativa para el EKF contiene seis doubles: contador, secuencia ancla, secuencia actual, dx, dy y dtheta (TCP 18021). La pose acumulada se envía por 18000 al comparador.

<div class="arch-note">La salida new_scan proviene de Ranging Sensor, mientras seq_scan proviene del contador del paquete. La coincidencia temporal de ambas señales debe verificarse en ejecución; el código de fcn incrementa el contador en cada llamada.</div>

Código: [fcn (.m)]({{ '/assets/arquitectura/matlab/fcn.m' | relative_url }}) · [lidar_odometry.py]({{ '/assets/arquitectura/python/lidar_odometry.py' | relative_url }}). La función [guardaRef (.m)]({{ '/assets/arquitectura/matlab/guardaRef.m' | relative_url }}) permanece en una rama comentada.

### VICON y mapa dirigido

`vicon.py` obtiene la pose del objeto configurado mediante VICON DataStream SDK, convierte milímetros a metros y corrige el rumbo. Simulink recibe tres doubles en TCP 18001, publica `x_VICON`, `y_VICON`, `theta_VICON` y `new_POSE`, y retransmite la pose al comparador por 18004 cuando hay dato nuevo. `qcar_map2.py` construye el grafo dirigido a partir de recorridos de la pista y exporta CSV y JSON. El script `cargar_mapa_qcar.m` prepara `MAPA_QCAR` de N × 5, con columnas x, y, θ, curvatura y distancia a bifurcación, y `MAPA_EDGES` con origen, destino y longitud. `GRAFO2` utiliza la primera matriz como constante para el control lateral.

Código: [vicon.py]({{ '/assets/arquitectura/python/vicon.py' | relative_url }}) · [qcar_map2.py]({{ '/assets/arquitectura/python/qcar_map2.py' | relative_url }}) · [cargar_mapa_qcar.m]({{ '/assets/arquitectura/matlab/cargar_mapa_qcar.m' | relative_url }}).

### Filtro de Kalman extendido

`kalman pose` encapsula `ekf_fusion` v5. El filtro mantiene seis estados principales (x, y, θ, escala gyro, sesgo gyro, escala de avance) y 40 clones de pose; los clones vinculan el incremento ICP con las secuencias históricas correspondientes. La revisión diagnóstica activa `MODO=1`, `USAR_RUEDA=true`, aplica una puerta de aceptación χ² de 16.27 y usa actualización Joseph de la covarianza. En esta revisión se restringe la ganancia de corrección de los estados 3–6; la actualización ICP es conservadora en posición. No se debe describir como una estimación activa del sesgo del gyro mediante ICP: el comentario de revisión indica que está deshabilitada.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/13-ekf-externo.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/13-ekf-externo.png' | relative_url }}" alt="Figura 12. Interfaz externa del EKF"></a><figcaption>Figura 12. Interfaz externa del EKF · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/19-ekf-interno.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/19-ekf-interno.png' | relative_url }}" alt="Figura 13. Interior del EKF, salidas de diagnóstico y envío al comparador"></a><figcaption>Figura 13. Interior del EKF, salidas de diagnóstico y envío al comparador · Seleccionar para ampliar.</figcaption></figure>

<div class="arch-note"><strong>Decisión de implementación.</strong> La conexión de theta_wheel a yaw_imu_in está indicada explícitamente en el código de ekf_fusion: usa el giro integrado en odometría wheel con dt medido y corrección de sesgo en reposo, no la integración independiente yaw_IMU con Ts fijo. VICON no es una medición del EKF.</div>

| Parámetro | Valor guardado |
|---|---:|
| Clones | 40 |
| Ruido base ICP posición | 0.08 m |
| Ruido proporcional ICP posición | 0.03 m/m |
| Ruido ICP angular | 0.10 rad |
| Gate ICP | 16.27 |

Código: [ekf_fusion (.m)]({{ '/assets/arquitectura/matlab/ekf_fusion.m' | relative_url }}).

### Comparación de trayectorias

El comparador recibe poses de VICON, LiDAR, Wheel y EKF, alinea la comparación por tiempo de recepción y calcula errores respecto a la referencia VICON. No genera las odometrías. El Scope `theta comparison` permite comparar orientaciones, aunque la entrada de `theta_lidar` aparece sin fuente conectada en la captura y el XML. La salida de Wheel se publica por TCP 18003; la rama de envío VO por 18008 está comentada.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/11-comparacion-theta.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/11-comparacion-theta.png' | relative_url }}" alt="Figura 14. Scope de comparación angular"></a><figcaption>Figura 14. Scope de comparación angular · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/12-envio-poses.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/12-envio-poses.png' | relative_url }}" alt="Figura 15. Envío de poses; salida Wheel activa y rama VO deshabilitada"></a><figcaption>Figura 15. Envío de poses; salida Wheel activa y rama VO deshabilitada · Seleccionar para ampliar.</figcaption></figure>

Código: [comparar_odometrias.py]({{ '/assets/arquitectura/python/comparar_odometrias.py' | relative_url }}).

## Predicción y control longitudinal

El control longitudinal está compuesto por dos predictores, un gestor de maniobras y el limitador PI en cascada. Las RNA estiman riesgo; no accionan directamente el motor. El gestor resuelve prioridades y el PI limita la petición resultante. Se conservan los estados y señales que sirven para diagnóstico y alertas.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/diagramas/control-longitudinal.svg' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/diagramas/control-longitudinal.svg' | relative_url }}" alt="Figura 16. Cadena longitudinal y arbitraje final"></a><figcaption>Figura 16. Cadena longitudinal y arbitraje final · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/04-adas-final.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/04-adas-final.png' | relative_url }}" alt="Figura 17. ADAS FINAL: predictores, gestor de maniobras, limitador y estados"></a><figcaption>Figura 17. ADAS FINAL: predictores, gestor de maniobras, limitador y estados · Seleccionar para ampliar.</figcaption></figure>

### Predictor de señalamientos

`ADAS_RNA_senalamientos` recibe `det_in`, `vel_in`, `thr_in`. Identifica alto, ceda y glorieta (clases 6, 8 y 3), utiliza ventanas históricas de velocidad y pedal y selecciona 12 características en el orden del entrenamiento. Normaliza los datos, aplica dos capas ocultas ReLU y una salida sigmoide. Los pesos se almacenan directamente en la función. La zona de decisión es 1.2 m, la confianza mínima 0.5 y la confirmación consecutiva es 10, 5 y 10 pasos para alto, ceda y glorieta respectivamente. La retención de distancia es 15 pasos. Las salidas son `flag_stop`, `flag_yield`, `flag_round`, `prob`, `senal` y `dist_senal`.

Código completo con pesos: [ADAS_RNA_senalamientos (.m)]({{ '/assets/arquitectura/matlab/ADAS_RNA_senalamientos.m' | relative_url }}).

### Predictor de semáforos

`ADAS_RNA_semaforos` procesa las clases 0 (amarillo), 2 (rojo) y 7 (verde), selecciona información temporal y calcula características relativas al comportamiento anterior a la detección. Obtiene pesos y normalización con `coder.load('modelo_semaforos.mat', ...)`, ejecuta dos capas ReLU y una salida sigmoide. Usa confianza mínima 0.5, referencia previa de 60 pasos, pérdida de detección durante 45 pasos para nueva pasada y 15 pasos consecutivos con probabilidad superior a 0.5 para activar la intervención. La distancia de cruce programada es 2.2 m. Los archivos MAT del modelo no se adjuntaron; deben recuperarse del entrenamiento para compilar.

Código: [ADAS_RNA_semaforos (.m)]({{ '/assets/arquitectura/matlab/ADAS_RNA_semaforos.m' | relative_url }}). La copia alternativa [ADAS_RNA_semaforos (.m)]({{ '/assets/arquitectura/matlab/ADAS_RNA_semaforos_alternativa.m' | relative_url }}) está comentada en la raíz.

### Gestor de maniobras

`adas_throttle_rna` recibe las banderas de los predictores, velocidad, pedal y color del semáforo. Los flancos de activación inician una maniobra, con prioridad alto > semáforo > ceda > glorieta. El estado de salida codifica libre (0), intervención (2) y salida (3). El modo identifica el tipo de maniobra: 1 alto, 2 ceda, 3 glorieta, 4 semáforo.

| Maniobra | Orden programada | Salida / límite |
|---|---|---|
| Alto | Tracción cero, luz de paro | 2 s bajo 0.03 m/s; máximo total 8 s |
| Semáforo | Tracción cero, luz de paro | Verde durante 0.2 s o máximo 15 s |
| Ceda | Tracción limitada a 0.07 y luz de paro | 2 s |
| Glorieta | Tracción limitada a 0.07 y luz de paro | 1.5 s |

<div class="arch-warn">Estos tiempos son condiciones programadas del prototipo de laboratorio, no garantías de detención ni reglas de circulación aplicables a un vehículo real. La tracción cero no equivale a frenado activo; la luz de paro es una salida de señalización.</div>

Código: [adas_throttle_rna (.m)]({{ '/assets/arquitectura/matlab/adas_throttle_rna.m' | relative_url }}).

### Limitador PI de velocidad

`limitador_velocidad_adas_qcar1` recibe `thr_rna`, `Vel`, la matriz de detección y el modo. Identifica clases 4 y 5 con confianza ≥0.80 durante tres iteraciones del modelo. Un límite más bajo se aplica al confirmarse; uno más alto se mantiene pendiente hasta recorrer la distancia estimada al señalamiento. Si no hay distancia válida, se supone 2.5 m. La entrada reset existe, pero no tiene conexión explícita en la raíz guardada. El PI estima un techo de tracción positiva a partir del error entre la referencia con margen y la velocidad; aplica el menor valor entre el techo y el pedal solicitado por la cadena. No acelera automáticamente para alcanzar el límite.

| Parámetro | Valor |
|---|---:|
| Referencia 20 km/h | 0.556 m/s |
| Referencia 50 km/h | 1.00 m/s (ajuste experimental) |
| Sin señal | 1.30 m/s |
| Kp / Ki | 0.45 / 0.12 |
| Margen | 0.035 m/s |
| Tope integral / throttle | 1.0 / 0.20 |

Código: [limitador_velocidad_adas_qcar1 (.m)]({{ '/assets/arquitectura/matlab/limitador_velocidad_adas_qcar1.m' | relative_url }}).

## Asistencia lateral

`MATLAB Function6` ejecuta `adas_carril`, que recibe `steering`, pose VICON, bandera `new_POSE`, `vel_count` en cuentas/s, marcha y `MAPA_QCAR`. El algoritmo evalúa un punto 0.15 m delante del centro del vehículo, busca nodos cercanos compatibles con su rumbo y considera el giro solicitado por el conductor al elegir una rama en las bifurcaciones. Calcula error lateral `e_lat`, error angular `e_psi` y una orden Stanley modificada con término anticipativo de curvatura.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/05-adas-carril.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/05-adas-carril.png' | relative_url }}" alt="Figura 18. Control lateral y sus conexiones reales: pose VICON, mapa y giro del conductor"></a><figcaption>Figura 18. Control lateral y sus conexiones reales: pose VICON, mapa y giro del conductor · Seleccionar para ampliar.</figcaption></figure>

La expresión del código antes de saturar es:

```matlab
s_carril = atan(L_EJES * kappa) - K_PSI * e_psi ...
           - atan(K_LAT * e_lat / (V0 + v));
cmd = (1 - w) * sd + w * s_carril;
```

El peso `w` se modifica gradualmente; 0 representa mando del conductor y 1 la máxima contribución del seguidor. Se aplican restricciones adicionales para no imponer una corrección incompatible con la intención de giro, saturación de ±0.5 rad y validación de pose. La zona libre normal es 0.03 m; el borde nominal se obtiene de `(0.36−0.21)/2 = 0.075 m`. En bifurcaciones la tolerancia aumenta gradualmente hasta 0.10 y 0.20 m. Se inhibe en reversa o neutral o cuando falta una referencia válida.

| Parámetro | Valor |
|---|---:|
| K_LAT / K_PSI | 1.5 / 1.0 |
| V0 | 0.30 m/s |
| Distancia entre ejes | 0.256 m |
| Aumento / reducción de peso | 6 / 3 s⁻¹ |
| Distancia máxima de búsqueda | 0.30 m |

Código: [adas_carril (.m)]({{ '/assets/arquitectura/matlab/adas_carril.m' | relative_url }}).

## Interacción, cambio de modo y actuadores

El botón 4 se detecta dentro de `volante` y el contador de pulsos se transmite como double por TCP 18130. El asistente Python decide el modo usando voz o botón, y publica un double por TCP 18131. `GestorModoManejo` comprueba estado TCP y datos nuevos; tras 0.5 s sin latido devuelve modo manual. Acepta valores 1 y 2 cuando el enlace es válido, pero los selectores finales no implementan una diferencia entre ambos: cualquier valor superior a 0.5 selecciona la asistencia. No se afirma autonomía plena.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/diagramas/modo-y-registro.svg' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/diagramas/modo-y-registro.svg' | relative_url }}" alt="Figura 19. Flujo de interacción y registro"></a><figcaption>Figura 19. Flujo de interacción y registro · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/08-asistente-conductor.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/08-asistente-conductor.png' | relative_url }}" alt="Figura 20. Asistente conductor y distribución de estados de alertas"></a><figcaption>Figura 20. Asistente conductor y distribución de estados de alertas · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/18-voz-tcp.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/18-voz-tcp.png' | relative_url }}" alt="Figura 21. Envío de pulsos, recepción de modo y validación del enlace"></a><figcaption>Figura 21. Envío de pulsos, recepción de modo y validación del enlace · Seleccionar para ampliar.</figcaption></figure>

Código: [contar_pulsos (.m)]({{ '/assets/arquitectura/matlab/contar_pulsos.m' | relative_url }}) · [GestorModoManejo (.m)]({{ '/assets/arquitectura/matlab/GestorModoManejo.m' | relative_url }}) · [asistente_voz_simulink2.py]({{ '/assets/arquitectura/python/asistente_voz_simulink2.py' | relative_url }}).

### Arbitraje final y QCar

`Switch`, `Switch3` y `Switch1` seleccionan respectivamente tracción, dirección y luz de freno entre las señales manuales y asistidas, según `modo_final > 0.5`. `MinMax` combina `brakeLights` y `luz_paro_senalamientos` para formar `brakeLightsAdas`. `Mux1` construye `motorCMD` y `Mux7` reúne los ocho indicadores. `basicQCarIO1` encapsula la interfaz de hardware QUARC: HIL Initialize, HIL Read y HIL Write, saturación de comando, filtrado y desenvolvimiento de cuentas. Devuelve corriente, voltaje de batería, velocidad de motor y encoder. El gain de velocidad produce `Vel` en m/s para los predictores y PI; `vel_count` conserva cuentas/s para el controlador lateral.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/15-qcar-io.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/15-qcar-io.png' | relative_url }}" alt="Figura 22. Selectores manual/ADAS, indicadores e interfaz de actuadores"></a><figcaption>Figura 22. Selectores manual/ADAS, indicadores e interfaz de actuadores · Seleccionar para ampliar.</figcaption></figure>

### Alertas audibles

`empaquetar_estado_rna` transforma modo y estado en un vector de tres uint8 (alto, ceda, glorieta). `alerta_semaforo_voz` genera 0 (silencio), 1 (rojo detectado) y 2 (intervención activa). El subsistema `alertas_voz` concatena seis estados en el orden alto, semáforo, ceda, glorieta, carril y velocidad; los envía por TCP 18120. Python reproduce audios cuando cambia un estado. En la versión actual, la entrada de carril está sustituida por una constante cero; las alertas de carril no se encuentran habilitadas en esta configuración. El empaquetador de señales produce estados 2 y 3, no una alerta preventiva de estado 1 por sí mismo.

Código: [empaquetar_estado_rna (.m)]({{ '/assets/arquitectura/matlab/empaquetar_estado_rna.m' | relative_url }}) · [alerta_semaforo_voz (.m)]({{ '/assets/arquitectura/matlab/alerta_semaforo_voz.m' | relative_url }}) · [alertas_qcar_tcp.py]({{ '/assets/arquitectura/python/alertas_qcar_tcp.py' | relative_url }}).

## Registro y validación

El modelo incluye tres rutas de Host Disk. En el archivo (6), `Host Disk` (dataset de entrenamiento) y `Host Disk1` (validación general) están comentados; `Host Disk2` está activo y registra la validación de semáforos. `Mux3` tiene 18 entradas convertidas a double. El guion distingue escenarios de prueba según la configuración del operador; el valor guardado de `guion1` es 0.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/06-registro-semaforos.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/06-registro-semaforos.png' | relative_url }}" alt="Figura 23. Registro de validación de semáforos: 18 señales"></a><figcaption>Figura 23. Registro de validación de semáforos: 18 señales · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/07-registro-validacion.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/07-registro-validacion.png' | relative_url }}" alt="Figura 24. Registro general de validación, rama deshabilitada en esta versión"></a><figcaption>Figura 24. Registro general de validación, rama deshabilitada en esta versión · Seleccionar para ampliar.</figcaption></figure>

| Entradas de Mux3 | Señales |
|---|---|
| 1–5 | time_simulation, x_VICON, y_VICON, theta_VICON, new_POSE |
| 6–9 | Vel, throttle, componente de motorCMD, modo_final |
| 10–13 | flag_sem, prob_sem, color_sem, dist_sem |
| 14–18 | senial_infraccion, estado_infraccion_senalamientos, thr_rna, alerta_semaforo, guion1 |

La salida guarda un MAT-file v4 bajo `vueltas_eval_semaforos`. Los scripts de exportación se diseñaron para registros de entrenamiento con detecciones aplanadas; no deben aplicarse sin adaptar al registro de validación de 18 señales.

Código: [exportar_vuelta_csv.m]({{ '/assets/arquitectura/matlab/exportar_vuelta_csv.m' | relative_url }}) · [entrenamiento.m]({{ '/assets/arquitectura/matlab/entrenamiento.m' | relative_url }}).

## Interfaces de comunicación

Los paquetes tienen formatos propios; TCP transporta bytes ordenados y no preserva límites de mensaje. Los receptores deben reconstruir la longitud acordada o delimitar JPEG. Las direcciones son las guardadas en el SLX, no requisitos universales.

| TCP | Flujo | Datos |
|---:|---|---|
| 18006 | Simulink → PC visión | JPEG |
| 18007 | PC visión → Simulink | 60 float32 (6 × 10) |
| 18001 | PC VICON → Simulink | 3 doubles |
| 18003 / 18004 / 18005 | Simulink → comparador | Wheel / VICON / EKF, 3 doubles |
| 18020 | Simulink → ICP | LICP, 4332 bytes |
| 18021 | ICP → Simulink | 6 doubles |
| 18000 | ICP → comparador | Pose, 3 doubles |
| 18130 / 18131 | Simulink ↔ asistente | Pulsos / modo, 1 double |
| 18120 | Simulink → alertas | 6 uint8 |

Los servicios de visión, ICP, comparador y voz se configuran en `192.168.2.11` y VICON en `192.168.2.16`. Las ramas VO y cámara ojo de pez están comentadas. Cambiar las IP y rutas según el laboratorio.

## Biblioteca de código

Todos los `.m` de la tabla se extrajeron directamente de los elementos `script` de Stateflow que contienen las MATLAB Functions. No se reescribieron sus algoritmos. Las funciones auxiliares internas se conservan en el mismo archivo. Los nombres de archivo de descarga reflejan el nombre de la función; la copia alternativa de la RNA de semáforos tiene un sufijo para distinguirla. Para usar esa copia como función independiente, renombrarla al nombre de su declaración. Las funciones extraídas no sustituyen la configuración de tipos, dimensiones, bibliotecas QUARC ni las conexiones del modelo.

<div class="arch-nav"><a href="{{ '/assets/arquitectura/descargas/QCar1_hardware_deteciones4_v6.slx' | relative_url }}" download>Descargar modelo SLX</a><a href="{{ '/assets/arquitectura/descargas/codigo-arquitectura.zip' | relative_url }}" download>Descargar código completo ZIP</a></div>

| Ruta del bloque en SLX | Función descargable | Uso guardado |
|---|---|---|
| `ADD DISTANCE` | [addDepth]({{ '/assets/arquitectura/matlab/addDepth.m' | relative_url }}) | Presente en ruta habilitada |
| `Asistente de voz/MATLAB Function` | [GestorModoManejo]({{ '/assets/arquitectura/matlab/GestorModoManejo.m' | relative_url }}) | Presente en ruta habilitada |
| `Asistente de voz/MATLAB Function1` | [contar_pulsos]({{ '/assets/arquitectura/matlab/contar_pulsos.m' | relative_url }}) | Presente en ruta habilitada |
| `Eye Fish  Frontal/MATLAB Function1` | [contar_frames]({{ '/assets/arquitectura/matlab/contar_frames.m' | relative_url }}) | Rama comentada |
| `Eye Fish  Frontal/MATLAB Function2` | [contar_enviados]({{ '/assets/arquitectura/matlab/contar_enviados.m' | relative_url }}) | Rama comentada |
| `kalman pose/MATLAB Function` | [ekf_fusion]({{ '/assets/arquitectura/matlab/ekf_fusion.m' | relative_url }}) | Presente en ruta habilitada |
| `LIDAR Odometry/MATLAB Function` | [guardaRef]({{ '/assets/arquitectura/matlab/guardaRef.m' | relative_url }}) | Rama comentada |
| `LIDAR Odometry/MATLAB Function5` | [fcn]({{ '/assets/arquitectura/matlab/fcn.m' | relative_url }}) | Presente en ruta habilitada |
| `LimitadorVelocidad` | [limitador_velocidad_adas_qcar1]({{ '/assets/arquitectura/matlab/limitador_velocidad_adas_qcar1.m' | relative_url }}) | Presente en ruta habilitada |
| `MATLAB Function` | [empaquetar_estado_rna]({{ '/assets/arquitectura/matlab/empaquetar_estado_rna.m' | relative_url }}) | Presente en ruta habilitada |
| `MATLAB Function1` | [alerta_semaforo_voz]({{ '/assets/arquitectura/matlab/alerta_semaforo_voz.m' | relative_url }}) | Presente en ruta habilitada |
| `MATLAB Function2` | [adas_throttle_rna]({{ '/assets/arquitectura/matlab/adas_throttle_rna.m' | relative_url }}) | Presente en ruta habilitada |
| `MATLAB Function3` | [adas_semaforo]({{ '/assets/arquitectura/matlab/adas_semaforo.m' | relative_url }}) | Rama comentada |
| `MATLAB Function6` | [adas_carril]({{ '/assets/arquitectura/matlab/adas_carril.m' | relative_url }}) | Presente en ruta habilitada |
| `MATLAB Function7` | [adas_conos]({{ '/assets/arquitectura/matlab/adas_conos.m' | relative_url }}) | Rama comentada |
| `Red Neuronal Predictor Infracciónes Señalmientos` | [ADAS_RNA_senalamientos]({{ '/assets/arquitectura/matlab/ADAS_RNA_senalamientos.m' | relative_url }}) | Presente en ruta habilitada |
| `red neuronal semaforos prediccion` | [ADAS_RNA_semaforos]({{ '/assets/arquitectura/matlab/ADAS_RNA_semaforos.m' | relative_url }}) | Presente en ruta habilitada |
| `red neuronal semaforos prediccion1` | [ADAS_RNA_semaforos]({{ '/assets/arquitectura/matlab/ADAS_RNA_semaforos_alternativa.m' | relative_url }}) | Rama comentada |
| `Subsystem/MATLAB Function1` | [corregir_imu]({{ '/assets/arquitectura/matlab/corregir_imu.m' | relative_url }}) | Presente en ruta habilitada |
| `Subsystem/MATLAB Function2` | [estimar_yaw]({{ '/assets/arquitectura/matlab/estimar_yaw.m' | relative_url }}) | Presente en ruta habilitada |
| `VISUAL ODOMETRY/vo_depth_u8` | [vo_depth_u8]({{ '/assets/arquitectura/matlab/vo_depth_u8.m' | relative_url }}) | Rama comentada |
| `VISUAL ODOMETRY/vo_pack` | [vo_pack]({{ '/assets/arquitectura/matlab/vo_pack.m' | relative_url }}) | Rama comentada |
| `VISUAL ODOMETRY/vo_unpack` | [vo_unpack]({{ '/assets/arquitectura/matlab/vo_unpack.m' | relative_url }}) | Rama comentada |
| `volante/MATLAB Function` | [detectar_boton4]({{ '/assets/arquitectura/matlab/detectar_boton4.m' | relative_url }}) | Presente en ruta habilitada |
| `volante/MATLAB Function1` | [adaptador_qcar]({{ '/assets/arquitectura/matlab/adaptador_qcar.m' | relative_url }}) | Presente en ruta habilitada |
| `WHEEL Odometry/MATLAB Function1` | [odometria_encoder_gyro]({{ '/assets/arquitectura/matlab/odometria_encoder_gyro.m' | relative_url }}) | Presente en ruta habilitada |

### Scripts de soporte

| Programa | Propósito |
|---|---|
| [servidor_qcar_best2_jpeg.py]({{ '/assets/arquitectura/python/servidor_qcar_best2_jpeg.py' | relative_url }}) | Inferencia ONNX y transferencia JPEG |
| [lidar_odometry.py]({{ '/assets/arquitectura/python/lidar_odometry.py' | relative_url }}) | ICP point-to-line con Huber |
| [vicon.py]({{ '/assets/arquitectura/python/vicon.py' | relative_url }}) | SDK VICON y pose TCP |
| [comparar_odometrias.py]({{ '/assets/arquitectura/python/comparar_odometrias.py' | relative_url }}) | Evaluación de trayectorias |
| [qcar_map2.py]({{ '/assets/arquitectura/python/qcar_map2.py' | relative_url }}) | Construcción del grafo |
| [asistente_voz_simulink2.py]({{ '/assets/arquitectura/python/asistente_voz_simulink2.py' | relative_url }}) | Reconocimiento de voz y modo |
| [alertas_qcar_tcp.py]({{ '/assets/arquitectura/python/alertas_qcar_tcp.py' | relative_url }}) | Reproducción de audios |

### Inventario verificable del modelo

Los archivos CSV contienen el inventario estático completo: 942 entradas de bloque y 877 ramas de cable XML en 40 sistemas (incluyen adaptadores internos, bloques comentados y wrappers Stateflow). No equivalen a un número de algoritmos activos. Las conexiones Goto/From se representan por su etiqueta en el inventario de bloques, no como cables directos adicionales.

- [Inventario de bloques, etiquetas y valores]({{ '/assets/arquitectura/inventario/bloques.csv' | relative_url }})
- [Origen y destino de cada rama de cable]({{ '/assets/arquitectura/inventario/conexiones.csv' | relative_url }})
- [Resumen por sistema XML]({{ '/assets/arquitectura/inventario/sistemas.csv' | relative_url }})
- [Índice de las 26 funciones extraídas]({{ '/assets/arquitectura/inventario/funciones.csv' | relative_url }})

## Puesta en marcha y límites de reproducibilidad

Instalar MATLAB/Simulink y QUARC compatibles con QCar 1, preparar los CSV del mapa y cargar `MAPA_QCAR`, disponer de pesos ONNX y `modelo_semaforos.mat`, instalar los módulos Python correspondientes, configurar los audios y la clave de Groq mediante variables de entorno y comprobar los puertos de los servidores. Verificar el enlace VICON y los ejes de coordenadas antes de habilitar el movimiento. El código descargable incluye únicamente archivos disponibles; no se adjuntaron los pesos binarios, mapa CSV final, SDK propietario ni la carpeta de audios. No se han compilado o ejecutado Simulink, QUARC, Arduino ni los scripts con el hardware.

La inspección corresponde al SLX (6), no a una captura en ejecución. Las veinte capturas son evidencia visual del equipo de la versión anterior, y se interpretan junto con el archivo (6). No se recibió una vista panorámica única; el diagrama general es una síntesis propia. Las ramas comentadas (`VISUAL ODOMETRY`, `Eye Fish Frontal`, `adas_conos`, `adas_semaforo` y predictor alternativo) quedan disponibles para trazabilidad, no como funciones activas demostradas. El prototipo opera en una pista experimental; sus decisiones y límites no son una certificación SAE ni un sistema autorizado para vías públicas.
