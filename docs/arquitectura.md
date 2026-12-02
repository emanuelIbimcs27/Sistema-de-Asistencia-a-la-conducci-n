---
layout: default
title: "Arquitectura en Simulink"
nav_order: 2
parent: "Documentación"
---

<style>
.arch-hero {background:linear-gradient(120deg,#183842,#285c65);color:#fff;padding:1.6rem 1.8rem;border-radius:14px;margin:1rem 0 1.5rem}.arch-hero h1{color:white!important;margin:.2rem 0 .6rem}.arch-hero p{margin:.35rem 0;color:#e6f2f2}.arch-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));gap:.7rem;margin:1rem 0 1.5rem}.arch-stat{border:1px solid #d6e2e5;border-radius:10px;padding:.85rem;background:#f5f9fa;color:#163a43}.arch-stat strong{display:block;font-size:1.55rem;color:#28616b}.arch-nav{display:flex;flex-wrap:wrap;gap:.5rem;margin:1rem 0}.arch-nav a{border:1px solid #c6d7da;padding:.45rem .75rem;border-radius:8px;text-decoration:none}.arch-note{border-left:4px solid #28616b;background:#f0f7f7;padding:.9rem 1rem;margin:1rem 0;color:#173c44}.arch-warn{border-left:4px solid #b16a26;background:#fff7e9;padding:.9rem 1rem;margin:1rem 0;color:#533617}.arch-code{font-size:.88rem}.arch-pair{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:1rem}.q-evidence img{max-width:100%;height:auto;display:block;margin:auto}.q-evidence{margin:1.4rem 0}.q-evidence figcaption{font-size:.83rem;line-height:1.45;color:#52636b}
</style>

<style>
.arch-equation {overflow-x:auto;padding:.6rem .8rem;margin:.8rem 0;background:#f5f9fa;border-left:3px solid #82a9ad;border-radius:4px;color:#173c44;}
.arch-equation mjx-container[display="true"] {margin:.4em 0!important;}
</style>
<script>
window.MathJax = window.MathJax || {tex:{inlineMath:[['\\(','\\)']],displayMath:[['\\[','\\]']]},options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']}};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>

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

El proyecto desarrolla tres fuentes de trayectoria y una rama de fusión; VICON aporta una referencia externa y también se utiliza directamente en el control de carril (solo para validar el controlador pues al final se cambia por la pose basada en EKF). La odometría visual aparece en el SLX, pero está comentada. No se considera parte de la ruta activa.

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

El subsistema `LimitadorVelocidad` implementa la función `limitador_velocidad_adas_qcar1`. Su finalidad es prevenir el exceso de velocidad mediante un **límite dinámico de tracción**, no mantener una velocidad de crucero. La entrada `thr_rna` ya contiene las restricciones del gestor de alto, semáforo, ceda y glorieta; el PI solo puede reducir una solicitud positiva, de modo que no anula una orden de detenerse. El lazo se cierra con la velocidad medida por el encoder (`Vel`, en m/s), que retorna desde `basicQCarIO1` a través de la conversión de velocidad.

#### Entradas, salidas y memoria del controlador

| Señal | Significado |
|---|---|
| `throttle_entrada` | Tracción solicitada después del gestor de maniobras (`thr_rna`) |
| `Vel` | Velocidad medida, en m/s |
| `det` | Matriz 7 × 10; filas 1, 2 y 7: clase, confianza y distancia en metros |
| `modo_final`, `reset` | Selección de asistencia y reinicio del estado persistente |
| `throttle_out` | Tracción limitada que se publica como `throttle_adas` |
| `limite_kmh`, `v_lim_mps` | Límite nominal reconocido y referencia efectiva del vehículo a escala |
| `estado` | 0: sin señal; 1: límite 20; 2: límite 50; 3: manual |

Las variables persistentes conservan el límite, el candidato, el número de confirmaciones, la integral y el límite pendiente con su distancia restante. Por ello, perder de vista una señal no elimina automáticamente el límite vigente. La entrada `reset` existe, pero no tiene conexión explícita en la raíz guardada.

#### 1. Reconocimiento y confirmación del límite

En cada iteración se busca entre las diez columnas la detección de clase 4 o 5 con mayor confianza, siempre que sea al menos 0.80. Si no hay una detección elegible, el contador se reinicia; si cambia la clase, el contador empieza en uno. La confirmación requiere tres iteraciones consecutivas con la misma clase. Con un paso nominal de 1/30 s esto equivale a tres muestras del modelo (0.10 s de periodo acumulado), **no necesariamente tres imágenes independientes**.

<div class="arch-equation">\[j^*=\underset{j:\,c_j\in\{4,5\},\;p_j\geq0.80}{\operatorname{arg\,max}}\;p_j\]</div>

Aquí, <span class="arch-math">\(c_j\)</span> es el ID, <span class="arch-math">\(p_j\)</span> la confianza y <span class="arch-math">\(j^*\)</span> la columna elegida. La clase 4 corresponde a 20 km/h y la 5 a 50 km/h según las constantes de la función. Un primer límite o uno más restrictivo se aplica al confirmarse. Un aumento de límite queda pendiente hasta que se estima haber alcanzado la señal.

Para ese aumento, la distancia inicial se toma de la fila 7 si pertenece al intervalo [0.15, 4.0] m; de otro modo se usa 2.5 m. Una nueva lectura válida y menor puede reducir la distancia pendiente. Después se integra el avance con el módulo de la velocidad:

<div class="arch-equation">\[d_{p,k+1}=d_{p,k}-|v_k|T_s,\qquad T_s=\frac{1}{30}\;\mathrm{s}.\]</div>

Cuando <span class="arch-math">\(d_p\leq0\)</span>, se aplica el límite pendiente. Esta aproximación usa la magnitud de la velocidad, no una distancia recorrida sobre el grafo ni una comprobación independiente del sentido de marcha. El objetivo es no permitir una aceleración anticipada al detectar una señal más permisiva.

#### 2. Conversión de velocidades y margen preventivo

Para una escala geométrica 1:10, la conversión nominal elegida es:

<div class="arch-equation">\[v_{\mathrm{escala}}=\frac{V_{\mathrm{km/h}}}{3.6\cdot10}.\]</div>

De ahí se obtiene 20 km/h → 0.5556 m/s. Para 50 km/h la conversión daría 1.3889 m/s, pero la implementación final fija **1.00 m/s** como referencia experimental; no utiliza 1.3889 m/s. Sin señal confirmada se emplea 1.30 m/s. La referencia de intervención se adelanta mediante un margen de 0.035 m/s:

<div class="arch-equation">\[v_r=v_{\mathrm{lim}}-m,\qquad e_k=v_r-|v_k|,\qquad m=0.035\;\mathrm{m/s}.\]</div>

| Límite reconocido | Referencia efectiva | Umbral de corte de tracción |
|---|---:|---:|
| Sin señal | 1.300 m/s | 1.265 m/s |
| 20 km/h | 0.5556 m/s | 0.5206 m/s |
| 50 km/h | 1.000 m/s | 0.965 m/s |

El margen proporciona una intervención anticipada frente a la inercia y los retardos del sistema; no constituye una garantía de que la velocidad nunca supere el límite.

#### 3. Ley de control PI en tiempo discreto

El PI clásico combina un término proporcional al error actual y uno integral al error acumulado. En este prototipo se discretiza mediante la suma rectangular del error del paso actual y se emplea como **techo** de aceleración. Definiendo la saturación como:

<div class="arch-equation">\[\operatorname{sat}_{[a,b]}(z)=\min\bigl(b,\max(a,z)\bigr),\]</div>

la actualización, cuando existe una solicitud positiva, velocidad finita, asistencia activa y error positivo, es:

<div class="arch-equation">\[\begin{aligned}I_k&=\operatorname{sat}_{[0,I_{\max}]}(I_{k-1}+e_kT_s),\\u_{P,k}&=K_P e_k,\\u_{I,k}&=K_I I_k,\\u_{\mathrm{cap},k}&=\operatorname{sat}_{[0,u_{\max}]}(u_{P,k}+u_{I,k}).\end{aligned}\]</div>

El término proporcional reacciona a la diferencia instantánea: cuanto más cerca está el coche del umbral, menor es su contribución. El término integral acumula el error positivo con el tiempo, compensando en parte el esfuerzo de tracción necesario para avanzar. Su acumulación se limita a 1.0 m y se reinicia al cortar tracción, entrar en manual, recibir una solicitud no positiva o detectar velocidad inválida. Se trata de una protección sencilla contra la acumulación integral; no implementa realimentación anti-windup por diferencia de saturación.

| Parámetro | Valor en el SLX | Interpretación |
|---|---:|---|
| `DT` | 1/30 s | Periodo de actualización |
| `KP` | 0.45 | Tracción normalizada por m/s de error |
| `KI` | 0.12 | Tracción normalizada por m de error integrado |
| `I_MAX` | 1.0 m | Tope de integral |
| `THR_MAX` | 0.20 | Magnitud máxima del mando normalizado |
| `MARGEN` | 0.035 m/s | Adelanto del umbral de intervención |

No se implementa un término derivativo. Un PI es una elección coherente para este limitador: utiliza el error presente y acumulado sin diferenciar una velocidad susceptible de ruido. Esta es una justificación de diseño, no una comparación experimental PI frente a PID.

#### 4. Arbitraje: el PI no puede acelerar por cuenta propia

Primero se satura el mando recibido de la cadena longitudinal a ±0.20. La salida del bloque es:

<div class="arch-equation">\[\begin{aligned}u_s&=\operatorname{sat}_{[-0.20,0.20]}(u_{\mathrm{entrada}}),\\u_{\mathrm{out}}&=\begin{cases}u_s,&m_{\mathrm{modo}}<0.5\text{ o }u_s\leq0,\\0,&\text{velocidad inválida o }e_k\leq0,\\\min(u_s,u_{\mathrm{cap},k}),&\text{en otro caso}.\end{cases}\end{aligned}\]</div>

En modo manual, además, el selector final del vehículo toma el `throttle` manual en vez de `throttle_adas`. Si el conductor o el gestor de maniobras solicita cero o reversa, la función conserva esa orden saturada. Si la velocidad llega al umbral, corta la tracción positiva y reinicia la integral. **No aplica frenado activo ni calcula una aceleración autónoma.** La desaceleración depende de la dinámica física del QCar.

```matlab
% Fragmento original de limitador_velocidad_adas_qcar1
e = (v_lim_mps-MARGEN)-v;
if e <= 0
    throttle_out = 0;
    integ = 0;
    return;
end
integ = min(max(integ+e*DT,0),I_MAX);
u_cap = min(max(KP*e + KI*integ,0),THR_MAX);
throttle_out = min(throttle_out,u_cap);
```

#### 5. Ejemplo numérico del limitador

Supóngase que se confirmó el límite de 20 km/h, la velocidad es 0.40 m/s, se solicita un throttle de 0.15 y la integral anterior es cero. Es un cálculo ilustrativo de una iteración, no una medición experimental.

<div class="arch-equation">\[\begin{aligned}e_k&=0.55556-0.035-0.40=0.12056\;\mathrm{m/s},\\I_k&=0+0.12056/30=0.00402\;\mathrm{m},\\u_P&=0.45(0.12056)=0.05425,\\u_I&=0.12(0.00402)=0.00048,\\u_{\mathrm{out}}&=\min(0.15,0.05473)=0.05473.\end{aligned}\]</div>

Si se solicita 0.03 en esas condiciones, se conserva 0.03; si se alcanza 0.5206 m/s o más, el mando positivo pasa a cero. Así se mantiene la autoridad longitudinal del conductor dentro de la restricción calculada.

Código: [limitador_velocidad_adas_qcar1 (.m)]({{ '/assets/arquitectura/matlab/limitador_velocidad_adas_qcar1.m' | relative_url }}).

## Asistencia lateral

`MATLAB Function6` ejecuta `adas_carril`. Su objetivo no es conducir de manera autónoma por una ruta, sino ayudar al conductor a permanecer en su carril mediante un **seguidor Stanley modificado con control compartido**. La referencia es un mapa dirigido construido previamente con VICON. En el cableado guardado, la pose de entrada proviene directamente de VICON, no del EKF.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/05-adas-carril.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/05-adas-carril.png' | relative_url }}" alt="Figura 18. Control lateral y sus conexiones reales: pose VICON, mapa y giro del conductor"></a><figcaption>Figura 18. Control lateral y sus conexiones reales: pose VICON, mapa y giro del conductor · Seleccionar para ampliar.</figcaption></figure>

#### 1. Señales de entrada y representación del carril

| Entrada | Descripción |
|---|---|
| `steer_drv` | Giro solicitado por el conductor en radianes |
| `pose` | Vector [x, y, theta] en el marco VICON |
| `nuevo` | Indicador de recepción de una nueva pose |
| `vel` | Velocidad del motor en cuentas/s (`vel_count`) |
| `marcha` | 1 avance, 0 neutral, −1 reversa |
| `mapa` | Matriz `MAPA_QCAR` de N × 5: x, y, theta, curvatura, distancia al cruce |

Cada nodo <span class="arch-math">\(i\)</span> del mapa representa la geometría local del centro del carril:

<div class="arch-equation">\[M_i=(x_i,y_i,\theta_i,\kappa_i,d_{\mathrm{cruce},i}).\]</div>

El ángulo cero apunta hacia +Y y es positivo a la izquierda. La curvatura <span class="arch-math">\(\kappa_i\)</span> se expresa en m⁻¹; su signo indica el sentido de la curva. La velocidad usada por el seguidor se obtiene de las cuentas del encoder:

<div class="arch-equation">\[v=\left|K_v\,\mathrm{vel}\right|,\qquad K_v=\frac{1}{720\cdot4}\frac{13\cdot19}{70\cdot37}\,2\pi(0.033).\]</div>

El factor incorpora las constantes de resolución, transmisión y radio de rueda del código. La función utiliza el módulo de la velocidad y comprueba por separado que la marcha sea de avance.

#### 2. Punto de control adelantado y elección del nodo

El sistema evalúa la posición del frente del vehículo, a 0.15 m del centro. Con la convención angular de VICON:

<div class="arch-equation">\[\begin{aligned}x_f&=x-L_f\sin\theta,\\y_f&=y+L_f\cos\theta,\qquad L_f=0.15\;\mathrm{m}.\end{aligned}\]</div>

Para cada nodo se calcula la distancia al frente y la diferencia angular envuelta al intervalo de −π a π:

<div class="arch-equation">\[\begin{aligned}\Delta x_i&=x_f-x_i,&\Delta y_i&=y_f-y_i,\\d_i&=\sqrt{\Delta x_i^2+\Delta y_i^2},\\\Delta\theta_i&=\operatorname{atan2}\bigl(\sin(\theta-\theta_i),\cos(\theta-\theta_i)\bigr).\end{aligned}\]</div>

Se descartan nodos a más de 0.30 m o con diferencia de rumbo superior a 1.2 rad. Entre los elegibles, el coste de selección incorpora tanto la proximidad como la intención de giro:

<div class="arch-equation">\[\begin{aligned}J_i&=d_i+K_{\mathrm{int}}\left|\arctan(L\kappa_i)-s\,\delta_d\right|,\\i^*&=\operatorname{arg\,min}_i J_i.\end{aligned}\]</div>

Aquí L = 0.256 m es la distancia entre ejes, <span class="arch-math">\(K_{\mathrm{int}}=0.10\;\mathrm{m/rad}\)</span>, s = 1 es el signo de dirección configurado y <span class="arch-math">\(\delta_d\)</span> es el giro del conductor saturado a ±0.5 rad. El término anticipativo de curvatura favorece, en una bifurcación, el ramal compatible con el giro solicitado. No constituye un planificador de rutas: se evalúan todos los nodos elegibles sin recorrer explícitamente `MAPA_EDGES`.

#### 3. Error lateral y error angular

Para el nodo elegido, la tangente y la normal hacia la izquierda son:

<div class="arch-equation">\[\mathbf{t}_i=\begin{bmatrix}-\sin\theta_i\\\cos\theta_i\end{bmatrix},\qquad\mathbf{n}_i=\begin{bmatrix}-\cos\theta_i\\-\sin\theta_i\end{bmatrix}.\]</div>

El error lateral se obtiene proyectando la diferencia de posición sobre la normal. El código incluye una compensación geométrica de curvatura porque el punto de control se encuentra adelantado respecto al centro. Además, corrige la diferencia angular por la variación aproximada del rumbo a lo largo de ese adelanto:

<div class="arch-equation">\[\boxed{e_{\mathrm{lat}}=-\Delta x_i\cos\theta_i-\Delta y_i\sin\theta_i+\tfrac12\kappa_i L_f^2}\]</div>
<div class="arch-equation">\[\boxed{e_\psi=\Delta\theta_i+\kappa_iL_f}\]</div>

También se calcula el error lateral del centro del vehículo respecto al mismo nodo:

<div class="arch-equation">\[e_{\mathrm{cen}}=-(x-x_i)\cos\theta_i-(y-y_i)\sin\theta_i-\tfrac12\kappa_iL_f^2.\]</div>

El signo positivo indica desplazamiento o rumbo hacia la izquierda según la convención del modelo. Para determinar el riesgo de acercarse al borde se toma el peor de los dos errores laterales:

<div class="arch-equation">\[a=\max(|e_{\mathrm{lat}}|,|e_{\mathrm{cen}}|).\]</div>

#### 4. Ley Stanley modificada

El seguidor combina un término anticipativo de curvatura y dos términos de realimentación, uno angular y otro lateral. La relación cinemática del modelo bicicleta <span class="arch-math">\(\kappa=\tan\delta/L\)</span> permite obtener un giro nominal para una curva, aun cuando los errores sean pequeños. La ley implementada, antes de saturar, es:

<div class="arch-equation">\[\boxed{\delta_c^{\mathrm{raw}}=\arctan(L\kappa_i)-K_\psi e_\psi-\arctan\!\left(\frac{K_{\mathrm{lat}}e_{\mathrm{lat}}}{v+v_0}\right)}\]</div>

| Término | Función |
|---|---|
| <span class="arch-math">\(\arctan(L\kappa_i)\)</span> | Feedforward: anticipa el giro requerido por la curvatura local |
| <span class="arch-math">\(-K_\psi e_\psi\)</span> | Corrige el rumbo del vehículo respecto al carril |
| <span class="arch-math">\(-\arctan(K_{\mathrm{lat}}e_{\mathrm{lat}}/(v+v_0))\)</span> | Corrige el desplazamiento lateral; la velocidad modifica la intensidad de la respuesta |

El parámetro v₀ = 0.30 m/s evita una división por cero y suaviza la respuesta a velocidad baja. Con la convención configurada, un error lateral positivo produce un término correctivo hacia la derecha. El mando del seguidor queda limitado a ±0.5 rad (~28.65°):

<div class="arch-equation">\[\delta_c=s\,\operatorname{sat}_{[-0.5,0.5]}(\delta_c^{\mathrm{raw}}).\]</div>

#### 5. Zonas de intervención y tolerancia en bifurcaciones

El QCar tiene un ancho de 0.21 m y el carril un ancho de 0.36 m. La distancia lateral nominal entre el vehículo centrado y el borde es:

<div class="arch-equation">\[E_B=\frac{0.36-0.21}{2}=0.075\;\mathrm{m}.\]</div>

Lejos de intersecciones, la zona libre es ±0.03 m. La intervención aumenta entre 0.03 y 0.075 m. Cerca de bifurcaciones, donde las trayectorias pueden separarse, la función amplía progresivamente esas tolerancias. Para la distancia al cruce del nodo seleccionado:

<div class="arch-equation">\[\begin{aligned}f&=\operatorname{sat}_{[0,1]}\!\left(\frac{0.45-d_{\mathrm{cruce}}}{0.45-0.20}\right),\\e_L&=0.03+f(0.10-0.03),\\e_B&=0.075+f(0.20-0.075).\end{aligned}\]</div>

| Situación | Zona libre eL | Umbral eB |
|---|---:|---:|
| Lejos del cruce (≥ 0.45 m) | 0.030 m | 0.075 m |
| Transición (ejemplo: 0.325 m) | 0.065 m | 0.1375 m |
| Dentro de la zona (≤ 0.20 m) | 0.100 m | 0.200 m |

El peso objetivo de asistencia se calcula por interpolación saturada:

<div class="arch-equation">\[w^*=\operatorname{sat}_{[0,1]}\!\left(\frac{a-e_L}{e_B-e_L}\right).\]</div>

Con w* = 0 no se solicita corrección y con w* = 1 se solicita la máxima contribución del seguidor. El estado de invasión se activa cuando a > eB, aunque ese criterio es geométrico y no una medición directa del contacto de una llanta con la línea.

#### 6. Control compartido y transiciones suaves

Para evitar cambios bruscos del mando, el peso persistente no cambia instantáneamente al valor objetivo durante una corrección válida. Se limita su incremento y decremento por muestra:

<div class="arch-equation">\[w_k=w_{k-1}+\operatorname{sat}_{[-3T_s,6T_s]}(w^*-w_{k-1}).\]</div>

A 30 Hz puede aumentar hasta 0.20 por paso y disminuir hasta 0.10 por paso. El mando preliminar combina la intención del conductor y el giro del seguidor:

<div class="arch-equation">\[\boxed{\delta_{\mathrm{mix}}=(1-w_k)\delta_d+w_k\delta_c}\]</div>

La implementación incorpora una restricción adicional: no debilitar el giro del conductor si ya está corrigiendo más intensamente en el sentido que indica el error lateral. En el código, si s·e_lat > 0 se toma el mínimo entre el mando mezclado y el del conductor; en otro caso, el máximo. Cuando w ≤ 0 se impone el mando del conductor.

<div class="arch-equation">\[\delta_{\mathrm{cmd}}=\begin{cases}\delta_d,&w_k\leq0,\\\min(\delta_{\mathrm{mix}},\delta_d),&s\,e_{\mathrm{lat}}>0,\\\max(\delta_{\mathrm{mix}},\delta_d),&\text{en otro caso}.\end{cases}\]</div>

La corrección almacenada es <span class="arch-math">\(\Delta\delta=\delta_{\mathrm{cmd}}-\delta_d\)</span> y la salida final es <span class="arch-math">\(\operatorname{sat}_{[-0.5,0.5]}(\delta_d+\Delta\delta)\)</span>. Ante marcha distinta de avance, pose inválida, falta de nodo elegible o pose sin actualizar durante más de 0.30 s, se fija w = 0 y la corrección almacenada se multiplica por 0.8 en cada iteración; puede existir una corrección residual mientras decae. El selector final decide si aplica `steering_adas` o el giro manual.

```matlab
% Fragmento original del seguidor y la mezcla
s_carril = atan(L_EJES * kappa) - K_PSI * e_psi ...
           - atan(K_LAT * e_lat / (V0 + v));
s_carril = SIGNO_STEER * min(max(s_carril, -STEER_MAX), STEER_MAX);
cmd = (1 - w) * sd + w * s_carril;
```

| Parámetro | Valor en el SLX |
|---|---:|
| K_LAT / K_PSI | 1.5 / 1.0 |
| V0 | 0.30 m/s |
| L_EJES / L_FRENTE | 0.256 / 0.15 m |
| STEER_MAX | 0.5 rad |
| E_LIBRE / E_BORDE | 0.03 / 0.075 m |
| E_LIBRE_X / E_BORDE_X | 0.10 / 0.20 m |
| W_SUBE / W_BAJA | 6 / 3 s⁻¹ |
| D_BUSCA / RUMBO_MAX | 0.30 m / 1.2 rad |
| K_INTENC / T_POSE | 0.10 m/rad / 0.30 s |

#### 7. Ejemplo numérico del control de carril

Supóngase un tramo recto lejos de intersecciones, e_lat = 0.06 m, e_cen = 0.04 m, e_psi = 0.05 rad, v = 0.50 m/s, giro manual de 0.10 rad y peso anterior cero. Los valores son ilustrativos, no registros de una vuelta.

<div class="arch-equation">\[\begin{aligned}\delta_c&=0-0.05-\arctan\left(\frac{1.5(0.06)}{0.30+0.50}\right)\approx-0.1620\;\mathrm{rad},\\w^*&=\frac{0.06-0.03}{0.075-0.03}=0.6667,\\w_k&=\min(0.6667,6/30)=0.20,\\\delta_{\mathrm{mix}}&=0.80(0.10)+0.20(-0.1620)\approx0.0476\;\mathrm{rad}.\end{aligned}\]</div>

En esta primera muestra el sistema reduce el giro hacia la izquierda, sin exigir un cambio instantáneo al giro correctivo completo. Si el error permanece, el peso puede aumentar en muestras posteriores. El código selecciona el mínimo entre 0.0476 y 0.10, por lo que la salida es 0.0476 rad. El resultado real depende de la evolución de la pose y del mando humano.

#### 8. Estados y validación del controlador lateral

| Estado | Interpretación programada |
|---|---|
| 0 — LIBRE | Dentro de la zona libre y sin peso residual significativo |
| 1 — CORRIGIENDO | Peso objetivo positivo o peso previo > 0.02, sin superar el borde |
| 2 — INVASIÓN | Desviación geométrica superior al umbral del borde |
| 3 — SIN_REF | Pose inválida, antigua o sin nodo elegible |
| 4 — INHIBIDO | Marcha distinta de avance |

Para evaluar experimentalmente la intervención se pueden registrar `e_lat`, `e_psi`, `peso`, `estado`, el giro manual y el asistido en función de `time_simulation`. Los indicadores recomendados son la proporción de muestras fuera del umbral, el error lateral RMS, la duración de las intervenciones y la comparación entre modos. La interpretación debe considerar la ampliación de tolerancias en cruces y la validez de la pose. Estos indicadores son propuestas de evaluación, no resultados calculados aquí. Los parámetros corresponden al código guardado y no demuestran estabilidad o seguridad garantizada fuera de la pista.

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
