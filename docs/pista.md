---
layout: default
title: "Plataforma y pista"
nav_order: 1
parent: "Documentación"
---

# Plataforma y pista experimental

<style>
.pista-hero{background:#193b49;color:#fff;padding:1.7rem;border-radius:14px;margin:1rem 0 1.6rem}.pista-hero p{margin:.3rem 0;color:#e2edf0}.pista-hero strong{color:white}.pista-kicker{font-size:.73rem;text-transform:uppercase;letter-spacing:.13em;font-weight:700;color:#f5c4c8!important}.pista-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem;margin:1rem 0}.pista-card{border:1px solid #dce4e7;border-radius:12px;overflow:hidden;padding:1rem;background:#fff;color:#233843}.pista-card h3{margin:.2rem 0 .65rem!important;font-size:1.03rem!important}.pista-card p{font-size:.85rem;margin:.6rem 0}.pista-renders{display:flex;gap:.4rem;background:#1c252e;border-radius:8px;padding:.5rem;min-height:160px}.pista-renders a{flex:1;min-width:0}.pista-renders img{width:100%;height:215px;object-fit:contain;display:block}.pista-figure{margin:1.2rem 0!important}.pista-figure img{width:100%;border:1px solid #dce4e7;border-radius:9px}.pista-figure figcaption{font-size:.82rem;color:#526671;line-height:1.5}.pista-download{display:inline-block;margin:.25rem .25rem .25rem 0;padding:.42rem .7rem;border:1px solid #28616b;border-radius:6px;color:#23505a!important;text-decoration:none;font-weight:600;font-size:.8rem}.pista-download:hover{background:#e9f3f4}.pista-viewer{width:100%;height:240px;background:#eef3f5;border-radius:8px;display:block}.pista-note{border-left:4px solid #b3283d;background:#f9eff1;padding:.8rem 1rem;margin:1rem 0;color:#50343c}.pista-card img{max-width:100%}@media(max-width:650px){.pista-grid{grid-template-columns:1fr}.pista-renders img{height:190px}}
</style>
<script type="module" src="https://ajax.googleapis.com/ajax/libs/model-viewer/4.0.0/model-viewer.min.js"></script>

<div class="pista-hero"><p class="pista-kicker">Infraestructura experimental · QCar 1</p><p><strong>Diseño mecánico, señalización y control distribuido</strong></p><p>El entorno reproduce situaciones viales de interés para el ADAS: señales restrictivas, intersecciones, una glorieta y semáforos configurables de manera independiente.</p></div>

## 1. Plataforma y distribución del circuito

### 1.1. Vehículo experimental: Quanser QCar 1

El proyecto se implementó sobre el **Quanser QCar de primera generación (QCar 1)**, una plataforma robótica terrestre de escala 1:10 concebida para desarrollar y probar sistemas de percepción, navegación y control vehicular. A diferencia de una simulación puramente virtual, el vehículo físico permite observar los efectos de la latencia de comunicación, la dinámica del motor, el ruido de los sensores, la pérdida de referencias visuales y las entradas de un conductor real.

<figure class="pista-figure"><a href="{{ '/assets/pista/qcar/qcar-en-pista.jpg' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/qcar/qcar-en-pista.jpg' | relative_url }}" alt="QCar 1 físico circulando por la pista del proyecto"></a><figcaption><strong>QCar 1 durante la experimentación.</strong> Fotograma original del video de prueba de direccionales aportado por el equipo, recortado para mostrar el vehículo. No corresponde a una diapositiva ni a una imagen comercial.</figcaption></figure>

<div class="pista-grid">
<div class="pista-card"><h3>1:10 · Escala</h3><p>Vehículo instrumentado para ensayos controlados en laboratorio.</p></div>
<div class="pista-card"><h3>39 × 21 × 21 cm</h3><p>Dimensiones exteriores nominales del QCar según Quanser.</p></div>
<div class="pista-card"><h3>Jetson TX2</h3><p>Computación embarcada y acceso a sensores y actuadores.</p></div>
<div class="pista-card"><h3>30 Hz · Control</h3><p>Frecuencia nominal configurada en el modelo Simulink del proyecto.</p></div>
</div>

La plataforma ofrece tracción motorizada, dirección mediante servo y una tarjeta de adquisición de datos integrada. Esto permite que el mismo modelo de Simulink lea las mediciones, procese los mandos y envíe órdenes de actuación. Las redes neuronales, el mapa, los controladores y la interfaz del conductor se desarrollaron para el experimento; no son funciones de asistencia entregadas de fábrica por Quanser.

### 1.2. Ficha técnica del QCar 1

Las especificaciones nominales de esta tabla proceden de la [ficha oficial de Quanser para el QCar original](https://www.quanser.com/products/qcar/) y de la [documentación del controlador QUARC QCar](https://docs.quanser.com/quarc/documentation/qcar.html). No corresponden al QCar 2 ni a mediciones efectuadas durante las pruebas del equipo.

| Componente | Especificación nominal |
|:--|:--|
| Dimensiones exteriores | 39 × 21 × 21 cm |
| Masa con batería | 2.7 kg |
| Alimentación | LiPo 3S, 11.1 V, 3300 mAh, conector XT60 |
| Computadora embarcada | NVIDIA Jetson TX2, 8 GB de RAM LPDDR4 |
| GPU embarcada | NVIDIA Pascal, 256 núcleos CUDA |
| Cámara de profundidad | Intel RealSense D435 (RGB-D) |
| Visión periférica | Cuatro cámaras CSI de gran angular para cobertura de 360° |
| LiDAR 2D | Alcance nominal 12 m; barrido de 10–15 Hz |
| IMU | Nueve ejes: acelerómetro, giroscopio y magnetómetro triaxiales |
| Encoder del motor | 720 cuentas nominales por revolución antes de la transmisión |
| Comunicación | Wi-Fi 802.11 a/b/g/n/ac |
| Actuación | Motor de tracción y servo de dirección |
| Indicadores | Faros, luces de freno, reversa y direccionales |
| Interfaces ampliables | USB, GPIO, PWM, I²C, SPI, CAN, serie y entradas analógicas |

La autonomía, resolución efectiva y frecuencia de cada servicio dependen de las condiciones de funcionamiento. En particular, los 30 Hz del modelo de control no implican que el LiDAR, la inferencia visual ni el reconocimiento de voz produzcan una medición nueva en todos los pasos.

### 1.3. Sensores, actuadores y contribución al ADAS

La siguiente tabla relaciona el hardware con su utilización en el SLX final y los programas del proyecto. Distingue las prestaciones disponibles de las que se integraron efectivamente.

| Elemento | Uso dentro del proyecto | Señal o bloque asociado |
|:--|:--|:--|
| Cámara RGB D435 | Adquisición de imágenes para localizar señales y estados de semáforos mediante YOLO y ONNX Runtime. | `rgb_frame`, `RGB`, `OBJECT DETECTION` |
| Cámara de profundidad D435 | Estimación de distancia de los objetos detectados mediante la profundidad y los parámetros de cámara. | `depth_frame`, `intrin_rgb`, `intrin_depth`, `ADD DISTANCE` |
| LiDAR 2D | Escaneos del entorno para estimar desplazamientos relativos por ICP point-to-line robusto. | `LIDAR Odometry`, `icp_in`, `seq_scan` |
| Giroscopio | Medición de velocidad angular sobre el eje vertical y estimación de orientación. | `HIL Read`, `corregir_imu`, `wz_IMU`, `estimar_yaw` |
| Acelerómetro | Lectura de aceleración en los tres ejes. No se identifica como entrada directa del controlador de carril. | `a_raw` |
| Magnetómetro | Adquisición y corrección de mediciones magnéticas en la rama IMU; el yaw utilizado en la odometría se integra a partir del giroscopio. | `m_raw`, `mag_cal` |
| Encoder del motor | Cálculo de avance, velocidad y posición odométrica. | `enc_counts`, `vel_count`, `Vel` |
| Motor de tracción | Ejecución del mando de aceleración seleccionado; reducción de tracción al intervenir el ADAS. | `throttle`, `throttle_adas`, `motorCMD` |
| Servo de dirección | Ejecución del giro manual o corregido por el control de carril. | `steering`, `steering_adas`, `motorCMD` |
| Luces integradas | Señalización de maniobras mediante direccionales, freno, reversa y faros. | `indicatorAndLamps`, `brakeLightsAdas` |
| Telemetría eléctrica | Observación del voltaje de batería y corriente de motor. | `vbat`, salida de corriente de `basicQCarIO1` |
| Jetson TX2 e interfaz QUARC | Plataforma de adquisición y actuación del vehículo; los servidores Python cooperan mediante TCP/IP. | `basicQCarIO1`, `Stream Client` |
| Cámaras CSI periféricas | Disponibles en el QCar; no se acredita su empleo en la cadena de detección RGB-D de la versión final. | No se atribuyen a la ruta activa |

La cámara RGB-D y el LiDAR proporcionan información del entorno; el encoder y el giroscopio informan sobre el movimiento propio. El bloque `basicQCarIO1` constituye la frontera de actuación física: recibe el mando de motor/dirección y los ocho indicadores luminosos, y devuelve mediciones de velocidad, posición del encoder, corriente y voltaje. El sistema de detección no acciona el motor directamente: sus resultados atraviesan los predictores, las reglas de intervención, los controladores y los selectores de modo.

<figure class="pista-figure"><a href="{{ '/assets/arquitectura/capturas/15-qcar-io.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/15-qcar-io.png' | relative_url }}" alt="Conexiones reales de basicQCarIO1 en Simulink"></a><figcaption><strong>Interfaz física del vehículo.</strong> Captura original de Simulink: selección de mandos y luces, actuadores y realimentación del QCar.</figcaption></figure>

#### 1.3.1. Explorador interactivo del QCar 1

El explorador utiliza la geometría del paquete URDF de Quanser para el QCar de primera generación, convertida de las mallas STL a GLB. El conjunto se muestra en posición neutra con colores de visualización. Una fotografía del vehículo complementa las mallas para reconocer los detalles físicos que no están representados como piezas independientes.

<style>
.qcar-explorer-wrap{container-type:inline-size;border:1px solid #cedcde;border-radius:12px;overflow:hidden;background:#eef2ef;margin:1rem 0}
.qcar-explorer-frame{display:block;width:100%;height:720px;border:0}
@container (max-width: 690px){.qcar-explorer-frame{height:920px}}
.qcar-explorer-actions{display:flex;flex-wrap:wrap;gap:.6rem;margin:.7rem 0 1.1rem}
</style>

<div class="qcar-explorer-wrap"><iframe class="qcar-explorer-frame" title="Explorador del Quanser QCar 1 basado en las mallas del fabricante" src="{{ '/assets/qcar1-real/index.html' | relative_url }}" loading="lazy" allowfullscreen></iframe></div>

<div class="qcar-explorer-actions"><a class="pista-download btn" href="{{ '/assets/qcar1-real/index.html' | relative_url }}" target="_blank" rel="noopener">Abrir visor en una pestaña</a><a class="pista-download btn" href="{{ '/assets/qcar1-real/QCar1.glb' | relative_url }}" download>Descargar conjunto GLB</a><a class="pista-download btn" href="{{ '/qcar1-3d/' | relative_url }}">Ficha de exploración 3D</a></div>

**Cómo utilizar el explorador:** selecciona **Modelo 3D** para girar el vehículo y acercarte, o **Fotografía del vehículo** para consultar los marcadores sobre la imagen. El selector permite localizar componentes; el botón **Aislar pieza** está disponible únicamente para las ocho mallas separadas (cuerpo, LiDAR, cuatro ruedas y dos soportes de dirección). Los sensores sin malla independiente se localizan mediante marcadores basados en el URDF. No se incluye una vista explosionada.

| Conjunto | Representación en el visor | Relación con el ADAS |
|:--|:--|:--|
| Estructura | Cuerpo del vehículo (malla agrupada) | Soporte mecánico y montaje de sensores |
| Rodadura y dirección | Cuatro ruedas y dos soportes de dirección (mallas aislables) | Geometría de movimiento y actuación lateral |
| LiDAR 2D | Malla independiente y marcador | Nubes de puntos para odometría ICP |
| RealSense D435 | Marcador 3D y fotografía | Detección y estimación de distancia RGB-D |
| IMU | Marcador 3D | Medición inercial y localización |
| Cámaras CSI | Cuatro marcadores 3D | Equipamiento disponible; no implica su uso en la cadena final |
| Suspensión, defensa y altavoz | Marcadores en fotografía | Identificación de detalles físicos |

El visor utiliza `model-viewer` 4.1.0 incluido localmente y necesita un navegador compatible con WebGL. La fuente de la geometría es el [paquete qcar de Quanser](https://github.com/quanser/urdf_representations/tree/071f9a66eada8318adff5815bb0302f38ac8b1a0/qcar). Se conservan los STL, el URDF, los GLB y las licencias: [licencia Quanser BSD-3-Clause]({{ '/assets/qcar1-real/LICENCIA-Quanser.txt' | relative_url }}) y [licencia del visor]({{ '/assets/qcar1-real/LICENCIA-visor.txt' | relative_url }}). Las mallas corresponden a una representación de simulación; no constituyen un despiece de fabricación ni garantizan que todos los componentes internos estén modelados individualmente.

Consulta [Arquitectura en Simulink]({{ '/docs/arquitectura.html' | relative_url }}) y [Percepción por cámara]({{ '/docs/percepcion.html' | relative_url }}) para seguir las conexiones y algoritmos reales.

### 1.4. Geometría y conversión de mediciones

Los parámetros de implementación no se confunden con las dimensiones exteriores de catálogo. En las funciones `odometria_encoder_gyro` y `adas_carril` se utilizan los siguientes valores:

| Parámetro del modelo | Valor configurado | Aplicación |
|:--|:--|:--|
| Distancia entre ejes | 0.256 m | Compensación de curvatura y geometría de dirección |
| Radio de rueda | 0.033 m | Conversión de encoder a distancia |
| Cuentas por revolución del motor | 720 × 4 = 2880 | Decodificación en cuadratura asumida en el código |
| Relación motor–rueda | (13 × 19)/(70 × 37) | Conversión de revoluciones del motor a rueda |
| Ancho del vehículo | 0.21 m | Geometría de asistencia lateral |
| Ancho de carril | 0.36 m | Referencia geométrica del mapa y tolerancias |
| Punto de control adelantado | 0.15 m | Cálculo de error lateral |
| Paso nominal | 1/30 s | Ejecución del modelo |

La distancia incremental se obtiene multiplicando la diferencia de cuentas por el factor de conversión: `ds = ΔN × (1/2880) × [(13×19)/(70×37)] × 2π × 0.033 × K_DIST`. El código configura `K_DIST = 1` y contempla su calibración frente a una distancia de referencia. El factor geométrico, sin la corrección de calibración, es aproximadamente 6.87 micrómetros por cuenta. El margen lateral geométrico de referencia es `(0.36 − 0.21)/2 = 0.075 m`; no equivale a una garantía de no salir del carril en cualquier circunstancia.

<a class="pista-download" href="{{ '/assets/arquitectura/matlab/odometria_encoder_gyro.m' | relative_url }}" download>Descargar odometría MATLAB</a><a class="pista-download" href="{{ '/assets/arquitectura/matlab/adas_carril.m' | relative_url }}" download>Descargar asistencia de carril</a>

### 1.5. Equipamiento externo e infraestructura de pruebas

<figure class="pista-figure"><a href="{{ '/assets/pista/qcar/volante-y-qcar.jpg' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/qcar/volante-y-qcar.jpg' | relative_url }}" alt="Volante, estación de trabajo y QCar físico durante las pruebas"></a><figcaption><strong>Estación de conducción y vehículo.</strong> Fotograma original de la prueba de direccionales. A la izquierda se observa la interfaz humana y a la derecha el QCar sobre el circuito.</figcaption></figure>

| Equipo o recurso | Responsabilidad |
|:--|:--|
| Volante físico con pedales y botones | Permite al conductor solicitar aceleración, dirección y luces; un botón permite solicitar cambios de modo. El bloque `Host Game Controller` adquiere las entradas. |
| Estación de trabajo | Desarrollo de Simulink y ejecución de servicios Python, incluida la inferencia ONNX con CUDA. La GPU exacta de la estación no está acreditada en el material proporcionado. |
| Sistema VICON y PC de seguimiento | Obtención de posición y orientación del objeto instrumentado mediante DataStream SDK; construcción del mapa y referencia experimental. En el SLX final la pose VICON también alimenta la asistencia lateral. |
| Cuatro ESP32 y semáforos | Generación de escenarios de estados rojo, amarillo y verde, con secuencias controladas desde una aplicación Flask. |
| Red local | Interconexión de los procesos de control, percepción, pose y voz mediante TCP/IP; control de los semáforos mediante HTTP/JSON. |
| Pista física y señalización CAD | Entorno reproducible con curvas, cruces, glorieta, límites de velocidad y señales de prioridad. |
| Entrada y salida de audio | Interfaz vocal con el conductor mediante captura de micrófono y reproducción de mensajes en Python. No se atribuye el uso de los micrófonos o altavoz integrados del QCar sin evidencia de su conexión. |

### 1.6. Herramientas de desarrollo e integración

| Tecnología | Función dentro del sistema |
|:--|:--|
| MATLAB, Simulink y QUARC | Modelado, temporización, funciones de control, adquisición y actuación en hardware, registro experimental. |
| Python, NumPy y SciPy | Servicios de percepción, odometría ICP, análisis de trayectorias y comunicación. |
| OpenCV, YOLOv8 y ONNX Runtime/CUDA | Detección visual, preprocesamiento, postprocesamiento e inferencia acelerada. |
| Google Colab y Roboflow | Preparación y entrenamiento del detector y experimentación con modelos de aprendizaje. |
| VICON DataStream SDK | Adquisición de la pose externa para mapa, control lateral y evaluación. |
| Groq/Whisper, Edge TTS y Pygame | Transcripción de órdenes y reproducción de respuestas o alertas. |
| Autodesk Inventor | Diseño de componentes de señalización y estructura del semáforo. |
| Arduino IDE/ESP32, Flask, HTML, CSS y JavaScript | Firmware de los semáforos y panel de configuración. |
| GitHub Pages / Just the Docs | Publicación de los capítulos técnicos y recursos reproducibles. |

La documentación de arquitectura y los capítulos de percepción, fusión de sensores, control e interfaces desarrollan los algoritmos y sus conexiones. Esta sección establece primero la plataforma material sobre la que se ejecutaron.

### 1.7. Distribución del circuito experimental

La pista física proporciona escenarios controlados para evaluar percepción, predicción de infracciones y respuesta del vehículo. Los señalamientos están distribuidos de manera que el conductor deba modificar su velocidad o dirección de acuerdo con las situaciones reproducidas.

<figure class="pista-figure"><a href="{{ '/assets/pista/pista-anotada.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/pista-anotada.png' | relative_url }}" alt="Fotografía real anotada de la pista"></a><figcaption><strong>Circuito experimental.</strong> Distribución de las señales, accesos y semáforos. Las anotaciones indican su ubicación; no constituyen un plano métrico.</figcaption></figure>

| Elemento | Cantidad en la pista | Función experimental |
|:--|--:|:--|
| Alto | 1 | Detención ante señal restrictiva. |
| Ceda el paso | 2 | Reducción de velocidad durante la aproximación. |
| Glorieta | 1 | Reducción de velocidad antes del acceso. |
| Límite de 20 km/h | 1 | Cambio de referencia del limitador de velocidad. |
| Límite de 50 km/h | 1 | Cambio de referencia del limitador de velocidad. |
| Semáforos ESP32 | 4 | Generación de estados luminosos y secuencias temporales. |

Las señales y semáforos ofrecen referencias visuales para el detector; no envían directamente sus estados al controlador ADAS. El sistema de control de semáforos es una infraestructura auxiliar para establecer escenarios de prueba.

### 1.8. Marco de referencia

La navegación del QCar 1 utiliza un marco de referencia global fijo en el plano. La pose del vehículo se expresa como **[x, y, θ]**: la posición (x, y) en metros y la orientación θ (*yaw*) en radianes. θ se mide desde el eje X positivo y es positiva en sentido antihorario.

<figure class="pista-figure"><a href="{{ '/assets/figuras/marco_referencia_qcar.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/figuras/marco_referencia_qcar.png' | relative_url }}" alt="Marco de referencia global del QCar 1"></a><figcaption><strong>Marco de referencia del QCar 1.</strong> Ejes globales y orientación inicial del vehículo en la pose [0 m, 0 m, π/2 rad].</figcaption></figure>

El vehículo inicia en la pose **[0 m, 0 m, π/2 rad]**. Es decir, arranca en el origen y apunta hacia el eje Y positivo. La siguiente tabla resume la relación entre la orientación y la dirección del vehículo.

| Orientación θ | Dirección del vehículo |
|:--|:--|
| 0 rad | Eje X positivo |
| π/2 rad | Eje Y positivo (orientación inicial) |
| π rad | Eje X negativo |
| −π/2 rad | Eje Y negativo |

Todas las estimaciones de pose y las referencias de navegación se expresan en este marco.

## 2. Diseño mecánico de los señalamientos

Los modelos CAD se desarrollaron en Autodesk Inventor. La señalización vertical reproduce formas, colores y pictogramas de los elementos viales utilizados en el circuito. El diseño representado por los renders combina placas de distintas geometrías, postes perforados y bases de apoyo. La diferenciación visual entre las señales facilita su identificación mediante la cámara del QCar.

Las imágenes siguientes son renders originales aportados por el equipo, no diapositivas de la presentación. Selecciona una imagen para ampliarla.

<div class="pista-grid">
<article class="pista-card"><h3>Alto</h3><div class="pista-renders"><a href="{{ '/assets/pista/renders/alto.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/renders/alto.png' | relative_url }}" alt="Alto: Vista frontal"></a><a href="{{ '/assets/pista/renders/alto-posterior.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/renders/alto-posterior.png' | relative_url }}" alt="Alto: Vista posterior"></a></div><p>Placa octagonal roja con leyenda ALTO; poste y base de apoyo.</p></article>
<article class="pista-card"><h3>Ceda el paso</h3><div class="pista-renders"><a href="{{ '/assets/pista/renders/ceda.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/renders/ceda.png' | relative_url }}" alt="Ceda el paso: Vista frontal"></a><a href="{{ '/assets/pista/renders/ceda-posterior.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/renders/ceda-posterior.png' | relative_url }}" alt="Ceda el paso: Vista posterior"></a></div><p>Placa triangular invertida con borde rojo, leyenda y soporte vertical.</p></article>
<article class="pista-card"><h3>Glorieta</h3><div class="pista-renders"><a href="{{ '/assets/pista/renders/glorieta.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/renders/glorieta.png' | relative_url }}" alt="Glorieta: Vista frontal"></a></div><p>Placa circular con flechas que representan el sentido de circulación.</p></article>
<article class="pista-card"><h3>Límite de 20 km/h</h3><div class="pista-renders"><a href="{{ '/assets/pista/renders/limite-20.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/renders/limite-20.png' | relative_url }}" alt="Límite de 20 km/h: Vista frontal"></a><a href="{{ '/assets/pista/renders/circular-posterior.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/renders/circular-posterior.png' | relative_url }}" alt="Límite de 20 km/h: Vista posterior"></a></div><p>Placa circular con borde rojo y referencia numérica de velocidad.</p></article>
<article class="pista-card"><h3>Límite de 50 km/h</h3><div class="pista-renders"><a href="{{ '/assets/pista/renders/limite-50.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/renders/limite-50.png' | relative_url }}" alt="Límite de 50 km/h: Vista frontal"></a></div><p>Placa circular con referencia de 50 km/h y soporte perforado.</p></article>
</div>

### 2.1. Biblioteca CAD editable y visores 3D

Los archivos IPT corresponden a piezas de Inventor; los GLB son versiones de visualización 3D. Arrastra para girar el modelo y utiliza la rueda o el gesto de pinza para acercarte. Los visores usan [model-viewer](https://modelviewer.dev/) y necesitan un navegador compatible con WebGL y acceso a su biblioteca. Si no se carga el visor, los enlaces permiten descargar los archivos directamente.

<div class="pista-grid">
<article class="pista-card"><h3>Estampa de señalamiento</h3><model-viewer class="pista-viewer" src="{{ '/assets/pista/cad/estampa-senalamiento.glb' | relative_url }}" alt="Modelo 3D: Estampa de señalamiento" camera-controls touch-action="pan-y" loading="lazy" shadow-intensity="0.7"></model-viewer><p>Pieza de señalización identificada por el nombre del archivo.</p><a class="pista-download" href="{{ '/assets/pista/cad/estampa-senalamiento.ipt' | relative_url }}" download>Descargar IPT</a><a class="pista-download" href="{{ '/assets/pista/cad/estampa-senalamiento.glb' | relative_url }}" download>Descargar GLB</a></article>
<article class="pista-card"><h3>Placa de ceda el paso</h3><model-viewer class="pista-viewer" src="{{ '/assets/pista/cad/ceda.glb' | relative_url }}" alt="Modelo 3D: Placa de ceda el paso" camera-controls touch-action="pan-y" loading="lazy" shadow-intensity="0.7"></model-viewer><p>Geometría triangular de la señal.</p><a class="pista-download" href="{{ '/assets/pista/cad/ceda.ipt' | relative_url }}" download>Descargar IPT</a><a class="pista-download" href="{{ '/assets/pista/cad/ceda.glb' | relative_url }}" download>Descargar GLB</a></article>
<article class="pista-card"><h3>Soporte de señal</h3><p>Modelo editable disponible. No se proporcionó una exportación GLB de esta pieza.</p><p>Pieza de soporte de la señalización; se conserva el archivo de Inventor.</p><a class="pista-download" href="{{ '/assets/pista/cad/soporte.ipt' | relative_url }}" download>Descargar IPT</a></article>
<article class="pista-card"><h3>Placa circular de velocidad</h3><model-viewer class="pista-viewer" src="{{ '/assets/pista/cad/velocidad.glb' | relative_url }}" alt="Modelo 3D: Placa circular de velocidad" camera-controls touch-action="pan-y" loading="lazy" shadow-intensity="0.7"></model-viewer><p>Geometría circular empleada para representar límites de velocidad.</p><a class="pista-download" href="{{ '/assets/pista/cad/velocidad.ipt' | relative_url }}" download>Descargar IPT</a><a class="pista-download" href="{{ '/assets/pista/cad/velocidad.glb' | relative_url }}" download>Descargar GLB</a></article>
<article class="pista-card"><h3>Codo de soporte Quanser</h3><model-viewer class="pista-viewer" src="{{ '/assets/pista/cad/codo.glb' | relative_url }}" alt="Modelo 3D: Codo de soporte Quanser" camera-controls touch-action="pan-y" loading="lazy" shadow-intensity="0.7"></model-viewer><p>Componente tubular de unión, identificado por el archivo CAD.</p><a class="pista-download" href="{{ '/assets/pista/cad/codo.ipt' | relative_url }}" download>Descargar IPT</a><a class="pista-download" href="{{ '/assets/pista/cad/codo.glb' | relative_url }}" download>Descargar GLB</a></article>
<article class="pista-card"><h3>Frontal de semáforo</h3><model-viewer class="pista-viewer" src="{{ '/assets/pista/cad/frontal-semaforo.glb' | relative_url }}" alt="Modelo 3D: Frontal de semáforo" camera-controls touch-action="pan-y" loading="lazy" shadow-intensity="0.7"></model-viewer><p>Componente frontal del conjunto luminoso.</p><a class="pista-download" href="{{ '/assets/pista/cad/frontal-semaforo.ipt' | relative_url }}" download>Descargar IPT</a><a class="pista-download" href="{{ '/assets/pista/cad/frontal-semaforo.glb' | relative_url }}" download>Descargar GLB</a></article>
</div>

<a class="pista-download" href="{{ '/assets/pista/descargas/modelos-cad.zip' | relative_url }}" download>Descargar biblioteca CAD completa</a>

Los seis IPT se conservan sin modificar su contenido; se normalizaron los nombres de archivo para las rutas web. Los cinco GLB son piezas individuales, no ensamblajes completos. Los renders de Alto, Glorieta y ambos límites no implican que exista un IPT independiente para cada señal: se publican únicamente los modelos entregados. No se especifican cotas, material ni tolerancias de fabricación que no estén confirmados en los archivos o planos disponibles.

## 3. Diseño de los semáforos inteligentes

El conjunto representado en los renders dispone de una carcasa amarilla de tres luces, brazo horizontal, poste y base. El diseño permite ubicar la señal luminosa sobre la zona de circulación de la pista. Las vistas frontal y posterior permiten observar la geometría y el soporte del conjunto.

<div class="pista-grid">
<figure class="pista-figure"><a href="{{ '/assets/pista/renders/semaforo.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/renders/semaforo.png' | relative_url }}" alt="Render frontal del semáforo"></a><figcaption>Vista frontal: rojo, amarillo y verde.</figcaption></figure>
<figure class="pista-figure"><a href="{{ '/assets/pista/renders/semaforo-posterior.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/renders/semaforo-posterior.png' | relative_url }}" alt="Render posterior del semáforo"></a><figcaption>Vista posterior: carcasa y unión con el brazo.</figcaption></figure>

</div>

### 3.1. Electrónica y asignación de GPIO

Cada semáforo se controla mediante una ESP32 independiente. Según los firmwares, las tres salidas principales accionan transistores NPN 2N2222 y otras tres salidas se destinan a indicadores. Se emplea lógica activa alta (`HIGH` enciende y `LOW` apaga). Antes de activar un color, `apagarTodos()` desactiva las seis salidas. No se adjuntó un esquemático eléctrico, por lo que la tabla documenta el pinout de software y no un circuito de potencia completo.

| ESP32 | Verde | Amarillo | Rojo | Indicador V | Indicador A | Indicador R |
|:--|--:|--:|--:|--:|--:|--:|
| Semáforo 1 | 18 | 19 | 17 | 32 | 26 | 25 |
| Semáforo 2 | 18 | 19 | 15 | 32 | 26 | 25 |
| Semáforo 3 | 18 | 19 | 17 | 32 | 26 | 25 |
| Semáforo 4 | 19 | 4 | 17 | 32 | 26 | 25 |

El Semáforo 2 utiliza GPIO 15 para rojo; el Semáforo 4 modifica los pines verde y amarillo. Los dispositivos 1 y 3 comparten el pinout, pero tienen identificador y dirección IP distintos. En particular, los números impresos por el monitor serie no siempre coinciden con las macros GPIO del Semáforo 2; la tabla toma como fuente las definiciones `#define`, que gobiernan la ejecución.

### 3.2. Firmware Arduino

Los cuatro programas utilizan `WiFi.h`, `WebServer.h`, `ArduinoJson.h` y `ESPmDNS.h`. Durante `setup()` se configuran las salidas, se establece el estado rojo inicial, se conecta la ESP32 a la red y se inicia el servidor HTTP. En `loop()` se atienden las solicitudes y se intenta reconectar cada cinco segundos cuando se pierde Wi-Fi. No hay un retorno automático a rojo al perder comunicación en el código suministrado: el último estado permanece mientras el dispositivo siga funcionando.

El código siguiente muestra la lógica central (extracto de `applyColor`, omitiendo la impresión de diagnóstico):

```cpp
void applyColor(Color c) {
  apagarTodos();
  switch (c) {
    case GREEN:
      digitalWrite(VERDE, HIGH);
      digitalWrite(IND_VERDE, HIGH);
      break;
    case YELLOW:
      digitalWrite(AMARILLO, HIGH);
      digitalWrite(IND_AMARILLO, HIGH);
      break;
    case RED:
      digitalWrite(ROJO, HIGH);
      digitalWrite(IND_ROJO, HIGH);
      break;
    case OFF:
      break;
  }
  currentColor = c;
  sequenceNumber++;
}
```

<a class="pista-download" href="{{ '/assets/pista/firmware/Semaforo1/Semaforo1.ino' | relative_url }}" download>Firmware Semáforo 1</a>
<a class="pista-download" href="{{ '/assets/pista/firmware/Semaforo2/Semaforo2.ino' | relative_url }}" download>Firmware Semáforo 2</a>
<a class="pista-download" href="{{ '/assets/pista/firmware/Semaforo3/Semaforo3.ino' | relative_url }}" download>Firmware Semáforo 3</a>
<a class="pista-download" href="{{ '/assets/pista/firmware/Semaforo4/Semaforo4.ino' | relative_url }}" download>Firmware Semáforo 4</a>

<div class="pista-note"><strong>Publicación del firmware:</strong> se sustituyeron los valores originales de SSID y contraseña por marcadores configurables. Deben completarse localmente antes de cargar cada programa. Se conservaron las asignaciones GPIO y la lógica de control.</div>

## 4. Arquitectura de comunicación en la red local

El control se distribuye entre un servidor Flask en la computadora y cuatro servidores HTTP embebidos. El navegador se comunica con Flask, y Flask utiliza `requests` para enviar órdenes y consultar el estado de las ESP32. La red Wi-Fi común permite acceder a los dispositivos por sus direcciones IP privadas.

<figure class="pista-figure"><a href="{{ '/assets/pista/arquitectura-red.svg' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/arquitectura-red.svg' | relative_url }}" alt="Navegador, Flask y cuatro ESP32 conectadas en una red local"></a><figcaption>Arquitectura lógica de comunicación: HTTP y JSON entre el panel y los dispositivos. No representa conexiones eléctricas.</figcaption></figure>

| Dispositivo | Dirección IP configurada | Puerto HTTP |
|:--|:--|--:|
| Semáforo 1 | `192.168.2.201` | 80 |
| Semáforo 2 | `192.168.2.202` | 80 |
| Semáforo 3 | `192.168.2.203` | 80 |
| Semáforo 4 | `192.168.2.204` | 80 |
| Panel Flask | `127.0.0.1` (desde la propia PC) | 5000 |

Los firmwares configuran máscara `255.255.255.0` (/24) y gateway `192.168.2.1`. La PC debe estar conectada a una red con acceso a dicha subred. `devices.json` contiene las direcciones empleadas en las capturas; los valores iniciales alternativos de `app.py` (`172.22.61.101` a `.104`) solo se usan cuando no existe el archivo de configuración. Flask escucha en `0.0.0.0:5000`; desde otra computadora de la LAN se utiliza la IP real de la PC, no `127.0.0.1`.

### 4.1. API HTTP de cada ESP32

| Método | Ruta | Operación |
|:--|:--|:--|
| GET | `/` | Confirmar disponibilidad del servidor. |
| GET | `/api/state` | Consultar identificador, color, contador, IP, gateway, máscara, MAC y RSSI. |
| POST | `/api/color` | Aplicar color solicitado y devolver el estado. |
| OPTIONS | `/api/state`, `/api/color` | Responder a solicitudes CORS. |

Ejemplo de cuerpo JSON enviado para activar rojo:

```json
{"color":"red"}
```

El firmware valida el cuerpo, el formato JSON y los colores permitidos (`green`, `yellow`, `red`, `off`). El campo `color` de la respuesta representa el estado registrado por software; no mide físicamente la emisión de luz.

## 5. Panel web de control

La aplicación se desarrolló con Python y Flask para el backend, `requests` para la comunicación HTTP, HTML y JavaScript para la interfaz y CSS para el diseño responsivo. No es necesario ejecutar un programa distinto para cada semáforo: el panel inicia desde `app.py`, carga la plantilla `templates/index.html` y sirve `static/style.css`.

### 5.1. Dispositivos y configuración de IP

<figure class="pista-figure"><a href="{{ '/assets/pista/interfaz/dispositivos.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/interfaz/dispositivos.png' | relative_url }}" alt="Panel de cuatro semáforos con direcciones IP y botones individuales"></a><figcaption>Vista de dispositivos: selección, indicadores de conectividad, estado luminoso y botones R, A, V y OFF.</figcaption></figure>

El navegador carga la configuración desde `/api/devices`. La lista muestra el estado de los cuatro dispositivos, permite editar sus nombres y direcciones IP y guarda los cambios en `devices.json`. El botón de actualización y el temporizador JavaScript de cinco segundos solicitan `/api/status`; Flask consulta a cada ESP32 mediante `GET /api/state` con timeout de 1.3 s por solicitud. El estado se consulta secuencialmente en el backend.

### 5.2. Control manual individual y grupal

<figure class="pista-figure"><a href="{{ '/assets/pista/interfaz/control-manual.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/interfaz/control-manual.png' | relative_url }}" alt="Controles manuales grupales de color"></a><figcaption>Selección de dispositivos y comandos manuales de rojo, amarillo, verde y apagado.</figcaption></figure>

La función JavaScript `sendSelected()` utiliza `Promise.all()` para solicitar cambios en los dispositivos seleccionados. El servidor recibe cada orden, detiene la secuencia anterior de ese dispositivo y envía `POST /api/color` a la IP correspondiente, con un timeout de 2 s. Los comandos grupales se solicitan de manera concurrente, pero no garantizan sincronización temporal exacta.

### 5.3. Secuencias independientes

<figure class="pista-figure"><a href="{{ '/assets/pista/interfaz/secuencias-1-2.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/interfaz/secuencias-1-2.png' | relative_url }}" alt="Editor de secuencias para semáforos 1 y 2"></a><figcaption>Secuencias de los dispositivos 1 y 2: orden de colores, duración, repetición e inicio o detención.</figcaption></figure>
<figure class="pista-figure"><a href="{{ '/assets/pista/interfaz/secuencias-3-4-registro.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/pista/interfaz/secuencias-3-4-registro.png' | relative_url }}" alt="Editor para semáforos 3 y 4 y registro de actividad"></a><figcaption>Secuencias de los dispositivos 3 y 4 y registro de actividad del navegador.</figcaption></figure>

Cada tarjeta dispone de una lista editable de pasos con color y duración en segundos. El preset de la interfaz es verde 8 s, amarillo 2 s y rojo 8 s. Se pueden agregar pasos, eliminar pasos, copiar la secuencia del primer semáforo y activar la repetición continua. Cada ESP32 tiene un hilo independiente en el backend; los cuatro pueden ejecutar secuencias con tiempos diferentes.

El servidor valida duraciones mayores que cero y de hasta 86 400 s. `preparar_secuencia()` solo transforma el orden exacto rojo → amarillo → verde: añade amarillo al final y, si no se repite, agrega un último rojo. El preset verde → amarillo → rojo no se modifica. `sequence_worker()` envía un color, espera la duración con `stop_evt.wait(duracion)` y avanza al siguiente paso; ante una respuesta fallida termina. La detención manual de una secuencia envía el estado `off`. El indicador «Ejecutando» de la interfaz refleja el inicio aceptado por Flask, no confirma que cada comando físico se haya ejecutado ni se actualiza automáticamente al terminar el hilo.

Ejemplo del fragmento de ejecución temporal (extracto de `sequence_worker`):

```python
ok, resultado = send_color(d, color_actual)
if not ok:
    return
if stop_evt.wait(duracion):
    break
```

### 5.4. Registro y diagnóstico

El panel registra las operaciones y errores con hora local. Las capturas proporcionadas se tomaron sin los semáforos físicos disponibles: por eso aparecen «Sin respuesta» y `0/4 ESP32 en línea`. Demuestran la interfaz y sus funciones configurables, pero no constituyen una validación actual del encendido de las luces. El registro reside en el navegador; no se implementa aquí un historial persistente de ensayos.

### 5.5. Endpoints del servidor Flask

| Método | Endpoint | Propósito |
|:--|:--|:--|
| GET | `/` | Renderizar la interfaz. |
| GET / POST | `/api/devices` | Leer o actualizar la configuración de los cuatro dispositivos. |
| GET | `/api/status` | Consultar su disponibilidad y estado. |
| POST | `/api/device/{id}/color` | Control manual y cancelación de secuencia previa. |
| POST | `/api/device/{id}/sequence/start` | Validar e iniciar una secuencia independiente. |
| POST | `/api/device/{id}/sequence/stop` | Interrumpir la secuencia y solicitar apagado. |

## 6. Descarga del proyecto e instalación

<a class="pista-download" href="{{ '/assets/pista/descargas/control-semaforos.zip' | relative_url }}" download>Descargar proyecto completo de semáforos</a>

<a class="pista-download" href="{{ '/assets/pista/descargas/app.py' | relative_url }}" download>Servidor Flask</a>
<a class="pista-download" href="{{ '/assets/pista/descargas/index.html.txt' | relative_url }}" download>HTML y JavaScript (fuente)</a>
<a class="pista-download" href="{{ '/assets/pista/descargas/style.css.txt' | relative_url }}" download>CSS (fuente)</a>
<a class="pista-download" href="{{ '/assets/pista/descargas/devices.json' | relative_url }}" download>Configuración JSON</a>
<a class="pista-download" href="{{ '/assets/pista/descargas/requirements.txt' | relative_url }}" download>Dependencias</a>

El ZIP conserva los archivos de la aplicación y los cuatro firmwares con credenciales sustituidas. La estructura al descomprimir es:

```text
Control_Semaforos/
├── app.py
├── devices.json
├── requirements.txt
├── README.md
├── templates/index.html
├── static/style.css
└── firmware/
    ├── Semaforo1/Semaforo1.ino
    ├── Semaforo2/Semaforo2.ino
    ├── Semaforo3/Semaforo3.ino
    └── Semaforo4/Semaforo4.ino
```

### Puesta en marcha

1. Instalar el entorno Arduino con soporte ESP32 y la biblioteca ArduinoJson. Abrir cada sketch, configurar localmente SSID y contraseña y comprobar las asignaciones GPIO de la unidad física. Cargar el programa correspondiente a cada placa.
2. Conectar las ESP32 y la PC a la red de laboratorio; verificar las direcciones en el monitor serie (115200 baudios) y evitar duplicados.
3. Desde la carpeta `Control_Semaforos`, instalar las dependencias de Python (Flask 3.1.0 y requests 2.32.3) y ejecutar el servidor:

```bash
python -m pip install -r requirements.txt
python app.py
```

4. Abrir `http://127.0.0.1:5000` en la PC. Si cambió la red, corregir las IP en la interfaz o en `devices.json`.
5. Verificar que el estado indica cuatro dispositivos en línea; probar los comandos individuales antes de iniciar secuencias. Confirmar visualmente las luces y documentar los resultados.

<div class="pista-note"><strong>Alcance:</strong> se trata de infraestructura experimental de laboratorio, no de un controlador certificado de tráfico real. El código no incluye autenticación, coordinación de fases incompatibles ni garantía de estado seguro ante pérdida de red. Debe utilizarse en una LAN controlada; no exponer los puertos a Internet. GitHub Pages aloja esta documentación estática y sus descargas, no ejecuta el servidor Flask ni controla los semáforos.</div>

## 7. Relación con el ADAS

La infraestructura permite definir condiciones visuales reproducibles para las aproximaciones a semáforos. El estado luminoso lo establece el panel; el QCar debe identificarlo a partir de la cámara, incorporar la distancia obtenida mediante RGB-D y aplicar la lógica de predicción y control correspondiente. Así se separan el generador de escenarios y el sistema bajo evaluación.

**Fuentes de esta sección:** fotografía anotada del circuito, renders y piezas CAD proporcionados por el equipo, cuatro sketches Arduino, `app.py`, `devices.json`, `templates/index.html`, `static/style.css`, `requirements.txt`, README del panel y cuatro capturas de la interfaz. No se realizaron pruebas con los dispositivos físicos durante la preparación de esta documentación.
