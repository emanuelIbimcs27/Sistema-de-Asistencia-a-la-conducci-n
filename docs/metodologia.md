---
layout: default
title: "Objetivos y metodología"
nav_order: 5
parent: "Reporte"
---

# Objetivos y metodología

<style>
.met-hero{background:#193b49;color:#fff;border-radius:12px;padding:1.5rem;margin:1rem 0 1.5rem}.met-hero p{color:#e1edf0;margin:.35rem 0}.met-hero strong{color:#fff}.met-kicker{font-size:.73rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#f4c5cc!important}.met-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:1rem 0}.met-card{background:#f7fafb;color:#233843;border:1px solid #dce5e8;border-top:4px solid #28616b;border-radius:10px;padding:1rem}.met-card h3{margin:0 0 .45rem!important;font-size:1.03rem!important}.met-card p{font-size:.9rem;margin:.4rem 0}.met-step{font-size:.74rem;color:#28616b;font-weight:700;text-transform:uppercase;letter-spacing:.06em}.met-note{border-left:4px solid #b3283d;background:#f9eff1;color:#50343c;padding:.8rem 1rem;border-radius:0 6px 6px 0;margin:1rem 0}.met-flow{display:flex;align-items:stretch;gap:8px;flex-wrap:wrap;margin:1rem 0}.met-flow span{flex:1 1 110px;text-align:center;background:#e8f1f2;color:#23505a;border:1px solid #c8dfe1;border-radius:7px;padding:.65rem;font-weight:600;font-size:.82rem}.met-caption{font-size:.8rem;color:#526671}.met-gantt-wrap{overflow-x:auto;border:1px solid #dce4e7;border-radius:10px;margin:1rem 0;background:white}.met-gantt{border-collapse:collapse!important;width:100%;min-width:860px;table-layout:fixed;margin:0!important;font-size:.76rem!important;box-shadow:none!important}.met-gantt th,.met-gantt td{border:1px solid #dce4e7!important;padding:.32rem .18rem!important;text-align:center;min-width:0!important;vertical-align:middle}.met-gantt th{background:#193b49;color:white}.met-gantt .task{text-align:left;width:340px;padding:.45rem .55rem!important;white-space:normal;color:#233843}.met-gantt .phase td{background:#edf3f5;text-align:left;font-weight:700;padding:.4rem .55rem!important;color:#193b49}.met-gantt .week{width:38px}.met-gantt td.blank{background:#fff}.met-gantt td.a{background:#3975a5;color:white}.met-gantt td.b{background:#4e8058;color:white}.met-gantt td.c{background:#b66c32;color:white}.met-gantt td.d{background:#7864a0;color:white}.met-gantt td.e{background:#c86b70;color:white}.met-gantt td.f{background:#edbc48;color:#2b3741;font-weight:bold}.met-legend{display:flex;flex-wrap:wrap;gap:.55rem 1rem;font-size:.78rem;margin:.8rem 0}.met-legend span{display:inline-flex;align-items:center;gap:.35rem}.met-legend i{width:12px;height:12px;border-radius:2px;display:inline-block}.met-equation{overflow:auto;background:#f5f8f9;border:1px solid #e0e8eb;border-radius:8px;padding:.65rem 1rem;text-align:center;margin:.8rem 0;color:#233843}@media(max-width:650px){.met-grid{grid-template-columns:1fr}}
</style>

<div class="met-hero"><p class="met-kicker">Proyecto terminal · Metodología de ingeniería</p><p><strong>De la problemática vial a la validación de un prototipo físico</strong></p><p>El proyecto sigue cuatro fases de trabajo: análisis, requerimientos, diseño y validación. Cada fase genera evidencias técnicas que conectan las necesidades del conductor con la percepción, la predicción, el control compartido y la evaluación del sistema ADAS en el Quanser QCar 1.</p></div>

## 1. Objetivos del proyecto

### 1.1. Objetivo general

Desarrollar un sistema de asistencia a la conducción orientado al nivel 2 de automatización, capaz de intervenir sobre la velocidad, la solicitud de detención, la dirección y las luces de freno para prevenir infracciones viales en conductores principiantes en la Ciudad de México, mediante su implementación y evaluación en una plataforma vehicular a escala.

El objetivo consiste en integrar las funciones longitudinal y lateral con el conductor dentro del lazo de control. El conductor conserva la responsabilidad de supervisar el entorno y puede operar en modo manual. La denominación de nivel 2 describe el objetivo de diseño; no constituye certificación de una función automotriz de producción. En el prototipo, la solicitud de detención se realiza mediante el mando de tracción y las luces de paro, sin demostrar equivalencia con un sistema de frenado hidráulico de un automóvil real.

### 1.2. Objetivos específicos

<div class="met-grid">
<article class="met-card"><div class="met-step">Objetivo 01 · Análisis</div><h3>Identificar el problema</h3><p>Analizar los sistemas ADAS existentes y las infracciones relevantes de la Ciudad de México, seleccionando situaciones reproducibles con los recursos de laboratorio.</p><p><strong>Entregable:</strong> priorización de infracciones y escenarios E1–E6.</p></article>
<article class="met-card"><div class="met-step">Objetivo 02 · Diseño</div><h3>Definir la arquitectura</h3><p>Diseñar la arquitectura de hardware y software, especificar sensores, actuadores, comunicación, datos de entrada y salida e interfaces entre subsistemas.</p><p><strong>Entregable:</strong> testbed y arquitectura funcional.</p></article>
<article class="met-card"><div class="met-step">Objetivo 03 · Desarrollo</div><h3>Implementar el ADAS</h3><p>Desarrollar e integrar percepción RGB-D, localización, predicción neuronal, control longitudinal y lateral, interacción por voz y registro de datos en el QCar 1.</p><p><strong>Entregable:</strong> modelo Simulink/QUARC y programas asociados.</p></article>
<article class="met-card"><div class="met-step">Objetivo 04 · Evaluación</div><h3>Validar el desempeño</h3><p>Evaluar la respuesta del sistema ante escenarios viales controlados, comparar recorridos manuales y asistidos e identificar falsas intervenciones, omisiones y limitaciones.</p><p><strong>Entregable:</strong> registros, métricas y evidencias experimentales.</p></article>
</div>

## 2. Justificación y enfoque metodológico

La propuesta aborda la dificultad de reconocer señales y responder oportunamente durante la conducción con poca experiencia. No se limita a emitir una alerta: busca utilizar la percepción del entorno, las variables de movimiento y el mando del usuario para identificar riesgos e intervenir cuando las condiciones del controlador lo requieren. Algunas funciones comerciales ya combinan alertas y control activo; la diferenciación planteada por el equipo es su adaptación a escenarios viales seleccionados de CDMX y su evaluación integrada a escala.

### 2.1. Evaluación Real–Ganar–Vale la pena

La evaluación del concepto se organizó mediante el método Real–Ganar–Vale la pena, atribuido a Ulrich y Eppinger en la documentación original. Se usa como marco cualitativo para justificar la pertinencia, la diferenciación y la factibilidad del desarrollo, no como prueba de éxito comercial.

| Dimensión | Pregunta | Aplicación al proyecto |
|---|---|---|
| Real | ¿Existe una necesidad? | Las infracciones relacionadas con señalización, velocidad y carril justifican estudiar asistencia activa. El usuario objetivo es el conductor principiante. Armadoras, flotillas, aseguradoras y familias se consideran interesados potenciales, no compradores validados. |
| Ganar | ¿Qué aporta la solución? | Predicción de incumplimiento, intervención longitudinal y lateral, control compartido y retroalimentación por voz, integrados en una plataforma experimental. |
| Vale la pena | ¿Es viable evaluar el beneficio? | El testbed permite reducir costos y riesgos de desarrollo frente a pruebas iniciales en un automóvil real. Se busca medir la disminución de infracciones, no se cuantificaron ahorros económicos ni reducción de siniestros. |

### 2.2. Estrategia de investigación y desarrollo

Se adopta un enfoque aplicado de ingeniería con prototipado modular, integración progresiva y evaluación experimental comparativa. El sistema se descompone en subsistemas con interfaces definidas; se verifica cada uno antes de evaluar el comportamiento conjunto. La integración y la calibración se traslapan, tal como muestra el cronograma, porque los resultados de una prueba pueden exigir ajustes en etapas anteriores.

<div class="met-flow"><span>1. Analizar</span><span>2. Especificar</span><span>3. Diseñar e implementar</span><span>4. Validar y retroalimentar</span></div>

El alcance experimental se concentra en el QCar 1, a escala 1:10, con hardware físico. Las equivalencias con un automóvil real son conceptuales. No se realizaron ensayos de homologación, validación con tráfico público ni un estudio poblacional con conductores principiantes.

## 3. Fase 1 · Análisis

### 3.1. Investigación de sistemas de asistencia existentes (1.1)

El punto de partida fue identificar las funciones ADAS disponibles y sus objetivos, para seleccionar las capacidades que podían reproducirse en el prototipo.

| Sistema | Principio funcional | Relación con el proyecto |
|---|---|---|
| ISA – Intelligent Speed Assistance | Reconocer o conocer el límite y asistir en el cumplimiento. | Limitador de velocidad PI con señales de 20 y 50 km/h. |
| AEB – Autonomous Emergency Braking | Intervenir ante riesgo de colisión. | Referencia conceptual de intervención longitudinal; el prototipo aborda infracciones y no valida AEB de colisión. |
| LKA – Lane Keeping Assist | Corregir desviaciones de carril. | Stanley modificado y mapa de grafos. |
| ACC – Adaptive Cruise Control | Mantener velocidad y separación con otro vehículo. | Referencia para control longitudinal; no se implementó seguimiento de un vehículo precedente. |
| FCW – Forward Collision Warning | Alertar ante riesgo de colisión frontal. | Referencia para alertas preventivas; no equivale a la predicción de infracciones. |
| BSM, RCTA, DMS, APA | Punto ciego, tráfico cruzado, monitoreo del conductor y estacionamiento. | Funciones estudiadas como contexto, no implementadas en el alcance final. |

La comparación permite establecer qué funciones corresponden al proyecto y evita atribuirle capacidades comerciales que no se validaron.

### 3.2. Análisis del reglamento de tránsito de CDMX (1.2)

Se identificaron conductas relacionadas con velocidad, incumplimiento de señalización, preferencia de paso, uso de carriles, distracciones y otros comportamientos. El estudio sirvió para definir los escenarios experimentales. Los límites de 20 y 50 km/h corresponden a las referencias nominales representadas en la pista, no a velocidades físicas del QCar.

Para el análisis de requisitos se consultaron el [Reglamento de Tránsito de CDMX](https://data.consejeria.cdmx.gob.mx/index.php/articulo-leyes-y-reglamentos/28-reglamentos/1029-reglamento-de-transito-del-distrito-federal), el [Manual de Dispositivos para el Control del Tránsito](https://semovi.cdmx.gob.mx/storage/app/media/Manuales/2024/MDCT_.pdf) y la [NOM-004-SEDATU-2023](https://sidof.segob.gob.mx/notas/docFuente/5723137) sobre diseño de vías urbanas, citados en el proyecto. Los umbrales del protocolo de pista son criterios experimentales propios y no sustituyen las obligaciones legales.

### 3.3. Priorización de infracciones (1.3)

Se emplearon dos criterios cualitativos: **relevancia**, que representa la importancia de la infracción considerando frecuencia y riesgo; y **viabilidad con QCar**, que representa la capacidad de detectar la condición mediante los sensores disponibles e intervenir físicamente. La escala ordinal es alta, media y baja; no representa una probabilidad ni un índice estadístico.

| Infracción | Relevancia | Viabilidad con QCar | Prioridad |
|---|---|---|---|
| Exceso de velocidad | Alta | Alta | Alta |
| No respetar señalización | Alta | Alta | Alta |
| Invasión o uso indebido de carril | Alta | Alta | Alta |
| Uso de teléfono celular | Media | Baja | Baja |
| No utilizar cinturón de seguridad | Media | Baja | Baja |
| Conducir bajo efectos del alcohol o sustancias | Alta | Baja | Baja |
| Estacionamiento indebido | Media | Media | Media |

La matriz reproduce la priorización cualitativa de la investigación. Las tres categorías de prioridad alta determinaron los seis escenarios E1–E6; el resto queda fuera del prototipo, independientemente de su importancia en seguridad vial.

## 4. Fase 2 · Requerimientos

### 4.1. Caracterización del usuario y escenarios (2.1)

El usuario representativo empleado en el diseño es un conductor joven de CDMX, con menos de un año de experiencia. Se definió una persona de diseño (Eric, 22 años) que enfrenta dificultades para observar oportunamente la señalización, adecuar la velocidad y actuar en intersecciones. Esta persona es una representación de las necesidades de diseño, no evidencia de una entrevista o participante real. Las necesidades identificadas son conservar el control, comprender las intervenciones y recibir apoyo oportuno sin aumentar innecesariamente la carga de trabajo.

| ID | Escenario | Riesgo a identificar | Respuesta planteada |
|---|---|---|---|
| E1 | Alto | Aproximación sin reducir suficientemente la velocidad. | Predecir incumplimiento, solicitar detención y emitir aviso. |
| E2 | Semáforo rojo | Aproximación a la línea de alto sin respuesta suficiente. | Identificar color y riesgo; gestionar la detención. |
| E3 | Ceda el paso | Aproximación con velocidad inadecuada. | Limitar tracción y advertir; no se verifica preferencia ante tráfico real. |
| E4 | Glorieta/curva | Entrada con velocidad inadecuada. | Reducción de velocidad; no se evalúa interacción con otros vehículos. |
| E5 | Límite de velocidad | Exceso de la referencia de 20 o 50 km/h. | Confirmar la señal y aplicar limitación PI. |
| E6 | Invasión del carril contrario | Desviación respecto a la trayectoria de referencia. | Corregir progresivamente la dirección con el mapa y la pose. |

### 4.2. De necesidades a requerimientos (2.2)

La trazabilidad establece una relación entre el problema, la función implementada y su método de verificación. Los requerimientos funcionales (RF) describen qué debe hacer el sistema; los no funcionales (RNF) expresan condiciones de operación y calidad. Los siguientes se derivan de la matriz original y se desarrollan con las interfaces del prototipo.

| ID | Necesidad / requerimiento | Implementación | Evidencia o verificación |
|---|---|---|---|
| RF1 | N1: detectar señales y estado de semáforos. | RealSense, YOLOv8, ONNX Runtime y `addDepth`. | mAP50, recall, matriz 7×10, distancia y evidencia visual. |
| RF2 | N2: estimar posición, orientación y velocidad. | Encoder/IMU, LiDAR ICP, EKF y VICON. | RMSE de trayectoria y registro de velocidad. |
| RF3 | N3: anticipar incumplimientos. | Predictores RNA para señalamientos y semáforos. | F1 por pasada y tiempo de anticipación. El carril y los límites utilizan lógica geométrica y de control, no necesariamente una RNA. |
| RF4 | N4: detener o limitar velocidad. | `adas_throttle_rna` y `limitador_velocidad_adas_qcar1`. | Velocidad, tracción, estado de maniobra, eventos de detención. |
| RF5 | N4: corregir dirección. | `adas_carril`, mapa de grafos y pose. | Error lateral y conteo de cruces de línea central. |
| RF6 | N6: informar de la intervención. | Estados de alerta, reproducción de audio y luces de paro. | Evidencia de transición y funcionamiento físico. |
| RF7 | N7: activar/desactivar asistencia sin soltar el volante. | Botón, asistente Whisper y `GestorModoManejo`. | Transiciones de modo, comandos y estado de enlace. |
| RNF1 | N5: preservar autoridad humana y no incrementar la solicitud de tracción. | Arbitraje manual/ADAS, saturaciones y mezcla de dirección. | Comparación del mando solicitado y aplicado, transición a manual. |
| RNF2 | N8: limitar falsas intervenciones y omisiones. | Confirmación, umbrales y lógica de estados. | Comparación con las oportunidades de infracción y las vueltas C. |
| RNF3 | N8: desactivación segura ante falla. | Gestión de modo y supervisión de enlace. | Pruebas específicas de pérdida de conexión; su verificación integral queda pendiente si no hay registros. |

<div class="met-note"><strong>Alcance de la trazabilidad:</strong> una función programada no equivale a un requisito verificado. La tabla distingue los métodos de verificación previstos de los resultados que efectivamente se obtuvieron. Por ejemplo, el registro de alertas de carril no demuestra por sí mismo que el audio de carril estuviera activo.</div>

### 4.3. Métricas y valores objetivo (2.3)

Se establecieron metas de diseño para evaluar los subsistemas y el comportamiento integral. La tabla conserva los objetivos cuantitativos de la presentación original; se añaden criterios de interpretación para evitar confundir métricas de entrenamiento, anticipación y latencia.

| Métrica | Req. | Meta / referencia | Verificación en QCar 1 |
|---|---|---|---|
| Anticipación de detección | RF1 | ≥ 0.5 s antes de línea de alto | Distancia de detección / velocidad, con referencia espacial de la línea y velocidad positiva. |
| mAP50 | RF1 | ≥ 0.90 | Evaluación del detector en imágenes etiquetadas. |
| F1 predictor | RF3 | ≥ 0.90 | Evaluación fuera de línea por pasada, especificando promedio y partición. |
| Latencia percepción → actuación | RF4, RF5 | ≤ 200 ms | Medir desde adquisición hasta aplicación del comando; no confundir con RTT aislado. |
| Error de posición | RF2 | ≤ 0.5 m en automóvil real (objetivo conceptual) | ≤ 0.05 m RMSE frente a VICON en pista. |
| Cruces de línea central | RF5 | 0 eventos | Pose y referencia de carril; duración mínima del protocolo. |
| Falsas intervenciones / omitidas | RF3, RNF2 | ≤ 5% | Oportunidades con y sin infracción intencional, con denominador explícito. |
| Reducción de infracciones | Global | ≥ 50% frente a manual | Comparación de tasas por escenario entre A y B. |

#### Definición de las métricas

La precisión y la exhaustividad (recall) describen el comportamiento de clasificación. TP son positivos correctos, FP falsos positivos y FN falsos negativos. F1 combina ambas medidas mediante la media armónica:

<div class="met-equation"><strong>Precisión</strong> = TP / (TP + FP) &nbsp; · &nbsp; <strong>Recall</strong> = TP / (TP + FN)<br><strong>F1</strong> = 2 × Precisión × Recall / (Precisión + Recall)</div>

El mAP50 es la media de las precisiones promedio por clase considerando un umbral IoU de 0.50; no es una tasa de aciertos de infracciones. El F1 de los predictores debe reportarse por pasada cuando esa sea la unidad de evaluación, no confundirse con el F1 por fotograma.

Para la localización se utiliza el error euclidiano respecto a VICON y su raíz del error cuadrático medio (RMSE). Sean `(xᵢ, yᵢ)` la pose estimada y `(xᵢ*, yᵢ*)` la posición de referencia, temporalmente asociadas:

<div class="met-equation">eᵢ = √[(xᵢ − xᵢ*)² + (yᵢ − yᵢ*)²]<br>RMSE = √[(1/N) ∑ eᵢ²]</div>

Para calcular latencia extremo a extremo, se utiliza la diferencia entre el instante de aplicación de la orden y el instante de adquisición de la información que la originó. La anticipación es el intervalo disponible hasta el evento vial; una aproximación `d/v` supone velocidad constante y solo es válida si `d` representa la distancia restante relevante y `v > 0`.

La presentación también expone un ejemplo conceptual para un automóvil a 50 km/h: con 0.5 s de reacción y desaceleración constante de 3 m/s², la distancia de detención idealizada es aproximadamente 39 m:

<div class="met-equation">d = v tᵣ + v²/(2a) ≈ 13.89(0.5) + 13.89²/(2 × 3) ≈ 39.1 m</div>

Dividir esa distancia entre la velocidad inicial da aproximadamente 2.8 s de tiempo equivalente de recorrido, no el tiempo físico total de frenado. La referencia de 3 s discutida en la presentación es una motivación de anticipación; no reemplaza la meta tabulada de 0.5 s ni demuestra similitud dinámica entre escalas.

## 5. Fase 3 · Diseño, desarrollo e integración

### 5.1. Construcción del testbed (3.1)

Se seleccionó el Quanser QCar 1, vehículo experimental a escala 1:10, como plataforma de validación física. La pista se diseñó para reproducir rectas, curvas, bifurcaciones, glorieta, intersecciones y señalización vial. El modelado CAD de señales, postes y bases en Autodesk Inventor permitió desarrollar elementos representativos de los escenarios. Se incorporaron cuatro semáforos controlados por ESP32 mediante Wi-Fi, con un panel Flask capaz de configurar colores y secuencias independientes.

La infraestructura permite cambiar las condiciones de ensayo sin depender del tráfico real. Los semáforos se controlan como parte del testbed, no como una fuente directa de verdad del predictor desplegado: el ADAS identifica su estado visual mediante la cámara. Consulta [Plataforma y pista]({{ '/docs/pista.html' | relative_url }}) para los diseños CAD, firmware y descripción del QCar.

### 5.2. Diseño de arquitectura hardware/software (3.2)

El sistema se distribuye entre la plataforma móvil, el equipo de procesamiento, el seguimiento externo y las interfaces de usuario. Simulink/QUARC gestiona adquisición, señales y actuación. Los servidores Python realizan tareas de inferencia, ICP, recepción de pose, reproducción de audio y reconocimiento de voz. La red TCP/IP conecta los procesos con mensajes definidos; el panel de semáforos utiliza HTTP/JSON en la red local.

| Componente del prototipo | Equivalente conceptual en automóvil real |
|---|---|
| Intel RealSense RGB-D | Cámara frontal automotriz y sensores de profundidad según arquitectura. |
| LiDAR 2D | Radar o LiDAR automotriz, con prestaciones diferentes. |
| Encoder e IMU | Sensores de rueda e IMU de sistemas del vehículo. |
| VICON y mapa de grafos | Localización y referencia cartográfica; GNSS y mapa HD como posibles elementos. |
| MATLAB/Simulink, QUARC y PC | Unidad de cómputo y control automotriz. |
| Mando de tracción, dirección y luces | Actuadores vehiculares e interfaces de control. |
| Whisper mediante Groq | Interfaz de reconocimiento de voz, potencialmente embarcada. |
| Volante y pedales de laboratorio | Mandos de un conductor en vehículo real. |

La correspondencia no implica que los componentes tengan la misma precisión, dinámica, latencia o seguridad. Para escalar el sistema se requerirían requisitos adicionales de seguridad funcional, percepción y homologación.

### 5.3. Desarrollo de subsistemas (3.3)

| Subsistema | Método de desarrollo | Producto técnico |
|---|---|---|
| Percepción | Adquisición RGB-D, entrenamiento y exportación YOLOv8, inferencia ONNX y cálculo de distancia. | `matrix_detection` de 7×10 y servidor de detección. |
| Localización | Integración encoder/giroscopio, ICP point-to-line con Huber, EKF y referencia VICON. | Poses y comparador de odometrías. |
| Mapa | Registro de trayectorias con VICON, remuestreo y construcción del grafo dirigido. | CSV/JSON y `MAPA_QCAR`. |
| Predicción | Registro de pasadas, etiquetado, extracción de características, entrenamiento y evaluación agrupada. | RNA de señalamientos y RNA de semáforos. |
| Control longitudinal | Priorización de maniobras y limitación PI. | Tracción asistida, referencias y estados. |
| Control lateral | Selección de nodo, error lateral y angular, compensación de curvatura y mezcla Stanley. | Dirección asistida y peso de intervención. |
| Interacción | Reconocimiento de voz, botón, gestión de modo, alertas y luces. | Comandos manual/asistido y retroalimentación. |
| Registro | Concatenación de señales, almacenamiento MAT y exportación CSV. | Datos de entrenamiento y validación. |

El desarrollo modular permite analizar por separado errores de percepción, estimación, clasificación y control antes de observar el efecto combinado en el vehículo. Se conservaron ramas de experimentación, como odometría visual, que no deben confundirse con las activas en el modelo final.

### 5.4. Integración de los subsistemas (3.4)

La integración conecta las mediciones de la cámara y del vehículo con los predictores y controladores. Los comandos manuales proceden del volante; las ramas longitudinal y lateral generan las solicitudes asistidas. `modo_final` determina la selección antes de la interfaz `basicQCarIO1`. El bloque de registro conserva las señales necesarias para evaluar el comportamiento.

<div class="met-flow"><span>Sensores y volante</span><span>Percepción y estado</span><span>Predicción y control</span><span>Arbitraje</span><span>Actuadores y registro</span></div>

La configuración guardada del SLX utiliza un paso nominal de 1/30 s. Este paso no representa la frecuencia efectiva de inferencia de imágenes ni la latencia de red. La asistencia lateral de la versión inspeccionada utiliza directamente pose VICON; el EKF opera como rama de estimación y evaluación. Esta precisión técnica es importante porque la presentación describía VICON como referencia externa exclusivamente. Véase [Arquitectura en Simulink]({{ '/docs/arquitectura.html' | relative_url }}) para las conexiones y funciones.

## 6. Fase 4 · Validación experimental

### 6.1. Calibración y pruebas de subsistemas (4.1)

Antes de los ensayos comparativos se ajustaron sensores, testbed y subsistemas. VICON proporciona pose de referencia y permitió ubicar los señalamientos, las líneas de alto seleccionadas, arranque y meta. Se realizaron pruebas de percepción, localización, control y cambio de modo. La pista cuenta con cuatro semáforos físicos; el protocolo de validación registra tres líneas de alto de semáforo.

Como criterio de reproducibilidad, se recomienda conservar la versión exacta de Simulink, los pesos de las redes, los CSV del mapa, configuración de red, parámetros de control y archivos MAT de cada corrida. La existencia del modelo no garantiza que todos los registros estén habilitados simultáneamente: deben verificarse los Host Disk activos antes de cada experimento.

### 6.2. Diseño de las pruebas comparativas (4.2)

La presentación establece tres condiciones experimentales con la misma ruta de meta a meta. La variable de intervención es el modo de asistencia y la condición de conducción intencional. La unidad básica de comparación es la oportunidad de incumplimiento en un escenario, además de la vuelta completa.

<div class="met-grid">
<article class="met-card"><div class="met-step">Caso A · 20 vueltas</div><h3>Conducción con infracción intencional</h3><p>Sistema sin intervención sobre los mandos; la detección permite registrar las situaciones. Establece una línea base del comportamiento de incumplimiento.</p></article>
<article class="met-card"><div class="met-step">Caso B · 20 vueltas</div><h3>Conducción con asistencia activa</h3><p>Se mantienen las intenciones de incumplimiento y se habilita el ADAS. Se evalúa si la intervención reduce los eventos frente a A.</p></article>
<article class="met-card"><div class="met-step">Caso C · 10 vueltas</div><h3>Conducción correcta con ADAS</h3><p>El conductor intenta respetar las reglas con el sistema activo. Permite estudiar intervenciones innecesarias.</p></article>
<article class="met-card"><div class="met-step">Total · 50 vueltas previstas/reportadas</div><h3>Comparación por oportunidad</h3><p>Los denominadores efectivos pueden variar por escenario y disponibilidad de registros. No se deben imputar como correctas las oportunidades no observadas.</p></article>
</div>

Las variables dependientes comprenden eventos de infracción, velocidad, distancia, trayectoria, errores de carril, estado de intervención y comandos. Como condiciones de control se busca mantener la ruta, la pista, la plataforma y la configuración experimental comparables. No se documenta aleatorización de condiciones ni múltiples participantes; existe posible efecto de aprendizaje y orden de las vueltas.

#### Criterios operativos de evaluación

El protocolo establece reglas de laboratorio para etiquetar incumplimientos. No equivalen a definiciones legales completas de infracción.

| Escenario | Criterio de infracción utilizado en la evaluación |
|---|---|
| Alto | No detenerse al menos 0.5 s a una distancia de hasta 2 m del poste. |
| Ceda / glorieta | Cruzar la posición de la señal a más de 0.556 m/s (referencia de 20 km/h a escala). |
| Velocidad | Mantenerse por encima del límite durante más de 0.3 s consecutivos. |
| Semáforo | Cruzar la línea de alto con semáforo rojo; el color se obtiene de la detección registrada y el cruce de la posición. |
| Carril | Invadir el carril contrario al menos 0.1 s en los tramos T1–T3. |

En alto, el controlador programa una detención de dos segundos; la regla de evaluación de 0.5 s es distinta. En ceda y glorieta se mide la velocidad de aproximación, no la cesión efectiva ante otro vehículo. El uso de detección YOLO como referencia del color del semáforo introduce una dependencia respecto al propio sistema de percepción, que debe considerarse al interpretar los eventos.

### 6.3. Análisis de resultados y limitaciones (4.3)

La comparación global debe utilizar tasas normalizadas por las oportunidades válidas de cada escenario. Si `I_A` e `I_B` son los eventos de infracción y `N_A`, `N_B` las oportunidades válidas, se define:

<div class="met-equation">r_A = I_A / N_A &nbsp; · &nbsp; r_B = I_B / N_B<br>Reducción (%) = 100 × (r_A − r_B) / r_A, si r_A &gt; 0</div>

Una reducción positiva representa menor tasa de incumplimiento bajo asistencia. Si `r_A = 0`, el porcentaje relativo no está definido; debe informarse la diferencia absoluta. Las falsas intervenciones se cuantifican sobre oportunidades correctas y las omitidas sobre oportunidades que requerían intervención, dejando explícito si la unidad es pasada, evento o fotograma.

La fase de análisis identifica los casos en que la detección se pierde, el predictor interpreta incorrectamente la conducta, la intervención es insuficiente o el mando se activa sin necesidad. El proyecto reporta limitaciones relacionadas con el campo de visión de cámara en curvas, la diversidad de los datos de semáforos y el uso de un solo conductor. La comparación constituye evidencia del prototipo bajo las condiciones del testbed, no prueba estadística de beneficio para todos los conductores principiantes.

## 7. Cronograma del proyecto

El cronograma original organiza el trabajo en doce semanas de septiembre a noviembre de 2026. Se reconstruye aquí como tabla Gantt nativa de la página, conservando las actividades, intervalos y los dos hitos de la planeación original. Las semanas S1–S12 corresponden a los bloques de planeación de la presentación, sin asignar fechas diarias no especificadas. Desplaza horizontalmente la tabla si utilizas un dispositivo móvil.

<div class="met-legend"><span><i style="background:#3975a5"></i>Análisis</span><span><i style="background:#4e8058"></i>Requerimientos</span><span><i style="background:#b66c32"></i>Diseño</span><span><i style="background:#7864a0"></i>Validación</span><span><i style="background:#c86b70"></i>EGEL</span><span><i style="background:#edbc48"></i>Presentación final</span></div>

<div class="met-gantt-wrap" role="region" aria-label="Cronograma de doce semanas" tabindex="0">
<table class="met-gantt" aria-label="Cronograma del proyecto terminal">
<thead><tr><th rowspan="2" style="width:340px">Actividad</th><th colspan="4">Septiembre</th><th colspan="4">Octubre</th><th colspan="4">Noviembre</th></tr>
<tr><th class="week" scope="col">S1</th><th class="week" scope="col">S2</th><th class="week" scope="col">S3</th><th class="week" scope="col">S4</th><th class="week" scope="col">S5</th><th class="week" scope="col">S6</th><th class="week" scope="col">S7</th><th class="week" scope="col">S8</th><th class="week" scope="col">S9</th><th class="week" scope="col">S10</th><th class="week" scope="col">S11</th><th class="week" scope="col">S12</th></tr></thead>
<tbody>
<tr class="phase"><td colspan="13">Fase 1. Análisis</td></tr>
<tr><td class="task"><strong>1.1</strong> Investigar los sistemas de asistencia a la conducción existentes <small>(S1–S2)</small></td><td class="a" title="1.1: semana 1 planificada">●</td><td class="a" title="1.1: semana 2 planificada">●</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td></tr>
<tr><td class="task"><strong>1.2</strong> Analizar el Reglamento de Tránsito de la CDMX <small>(S1–S2)</small></td><td class="a" title="1.2: semana 1 planificada">●</td><td class="a" title="1.2: semana 2 planificada">●</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td></tr>
<tr><td class="task"><strong>1.3</strong> Priorizar las infracciones a atender <small>(S2–S3)</small></td><td class="blank">&nbsp;</td><td class="a" title="1.3: semana 2 planificada">●</td><td class="a" title="1.3: semana 3 planificada">●</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td></tr>
<tr class="phase"><td colspan="13">Fase 2. Requerimientos</td></tr>
<tr><td class="task"><strong>2.1</strong> Caracterizar al usuario y los escenarios de uso <small>(S2–S3)</small></td><td class="blank">&nbsp;</td><td class="b" title="2.1: semana 2 planificada">●</td><td class="b" title="2.1: semana 3 planificada">●</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td></tr>
<tr><td class="task"><strong>2.2</strong> Traducir las necesidades en requerimientos del sistema <small>(S3–S4)</small></td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="b" title="2.2: semana 3 planificada">●</td><td class="b" title="2.2: semana 4 planificada">●</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td></tr>
<tr><td class="task"><strong>2.3</strong> Definir métricas y valores objetivo (auto real y QCar) <small>(S3–S4)</small></td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="b" title="2.3: semana 3 planificada">●</td><td class="b" title="2.3: semana 4 planificada">●</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td></tr>
<tr class="phase"><td colspan="13">Fase 3. Diseño</td></tr>
<tr><td class="task"><strong>3.1</strong> Construir el testbed urbano a escala <small>(S3–S5)</small></td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="c" title="3.1: semana 3 planificada">●</td><td class="c" title="3.1: semana 4 planificada">●</td><td class="c" title="3.1: semana 5 planificada">●</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td></tr>
<tr><td class="task"><strong>3.2</strong> Diseñar la arquitectura de hardware y software (QCar y auto real) <small>(S4–S6)</small></td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="c" title="3.2: semana 4 planificada">●</td><td class="c" title="3.2: semana 5 planificada">●</td><td class="c" title="3.2: semana 6 planificada">●</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td></tr>
<tr><td class="task"><strong>3.3</strong> Desarrollar los subsistemas: percepción, localización, predicción, asistencias y voz <small>(S5–S10)</small></td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="c" title="3.3: semana 5 planificada">●</td><td class="c" title="3.3: semana 6 planificada">●</td><td class="c" title="3.3: semana 7 planificada">●</td><td class="c" title="3.3: semana 8 planificada">●</td><td class="c" title="3.3: semana 9 planificada">●</td><td class="c" title="3.3: semana 10 planificada">●</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td></tr>
<tr><td class="task"><strong>3.4</strong> Integrar los subsistemas en el QCar 1 <small>(S8–S11)</small></td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="c" title="3.4: semana 8 planificada">●</td><td class="c" title="3.4: semana 9 planificada">●</td><td class="c" title="3.4: semana 10 planificada">●</td><td class="c" title="3.4: semana 11 planificada">●</td><td class="blank">&nbsp;</td></tr>
<tr class="phase"><td colspan="13">Fase 4. Validación</td></tr>
<tr><td class="task"><strong>4.1</strong> Calibrar y probar sensores, testbed y subsistemas <small>(S6–S11)</small></td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="d" title="4.1: semana 6 planificada">●</td><td class="d" title="4.1: semana 7 planificada">●</td><td class="d" title="4.1: semana 8 planificada">●</td><td class="d" title="4.1: semana 9 planificada">●</td><td class="d" title="4.1: semana 10 planificada">●</td><td class="d" title="4.1: semana 11 planificada">●</td><td class="blank">&nbsp;</td></tr>
<tr><td class="task"><strong>4.2</strong> Ejecutar pruebas comparativas con conductores (manual vs. asistido) <small>(S11–S12)</small></td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="d" title="4.2: semana 11 planificada">●</td><td class="d" title="4.2: semana 12 planificada">●</td></tr>
<tr><td class="task"><strong>4.3</strong> Analizar resultados, limitaciones y mejoras <small>(S11–S12)</small></td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="d" title="4.3: semana 11 planificada">●</td><td class="d" title="4.3: semana 12 planificada">●</td></tr>
<tr class="phase"><td colspan="13">Hitos</td></tr>
<tr><td class="task"><strong>Examen EGEL (S7–S8)</strong></td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="e" title="Examen EGEL (S7–S8)">◆</td><td class="e" title="Examen EGEL (S7–S8)">◆</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td></tr>
<tr><td class="task"><strong>Presentación del proyecto terminal (30 de noviembre, S12)</strong></td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="blank">&nbsp;</td><td class="f" title="Presentación del proyecto terminal (30 de noviembre, S12)">★</td></tr>
</tbody></table></div>

<p class="met-caption">Cronograma de planeación. Reconstrucción propia a partir del cronograma original del proyecto (Proyecto Terminal V4, 30 de noviembre de 2026, p. 13). Las celdas coloreadas representan semanas programadas, no porcentajes de avance ni constancia de cumplimiento.</p>

### 7.1. Lectura del cronograma

| Periodo | Actividades dominantes | Relación con la siguiente etapa |
|---|---|---|
| Septiembre (S1–S4) | Investigación, priorización, requerimientos, comienzo del testbed y arquitectura. | Define qué se construye y cómo se verificará. |
| Octubre (S5–S8) | Arquitectura, desarrollo de subsistemas, calibración inicial, comienzo de integración y EGEL. | Permite pasar de componentes aislados a un sistema integrado. |
| Noviembre (S9–S12) | Desarrollo final, integración, calibración, ensayos comparativos, análisis y presentación. | Consolida la evidencia experimental y las limitaciones. |

El traslape de actividades es intencional: la calibración comienza en S6 mientras el desarrollo continúa hasta S10; la integración se programa entre S8 y S11. Los ensayos comparativos y el análisis se concentran en S11–S12, después del mayor esfuerzo de integración, y la presentación se sitúa en S12, el 30 de noviembre.

## 8. Entregables y criterios de cierre

| Fase | Entregable verificable | Criterio de cierre propuesto |
|---|---|---|
| Análisis | Matriz de priorización y escenarios E1–E6. | Alcance definido y justificación de exclusiones. |
| Requerimientos | RF, RNF, criterios y metas. | Relación explícita entre escenario, función y método de verificación. |
| Diseño | Pista, CAD, firmware, panel web, scripts, notebooks y SLX. | Interfaces documentadas y evidencia de integración. |
| Validación | Registros de prueba, métricas y videos. | Comparación por oportunidad, resultados interpretables y limitaciones identificadas. |

La metodología permite reconstruir el desarrollo desde el planteamiento hasta la prueba física. El resultado de cada requisito debe consultarse en la sección de evaluación; los objetivos de desempeño y los criterios de cierre no son resultados alcanzados automáticamente.

## 9. Investigación técnica aplicada y selección de tecnologías

La investigación bibliográfica no se limita a reunir definiciones: orienta las decisiones de alcance, los requisitos y la selección de hardware, modelos y controladores. El capítulo [Marco teórico]({{ '/docs/fundamentos.html' | relative_url }}) desarrolla los cinco ejes y su fundamento matemático. En esta sección se documenta su traducción metodológica a actividades y entregables. La organización siguiente es una reconstrucción técnica de la investigación a partir de los archivos del proyecto; no se presenta como una revisión sistemática con búsquedas y criterios de exclusión registrados contemporáneamente.

### 9.1. Estrategia de investigación documental

Para justificar una tecnología conviene distinguir tres niveles de evidencia: las fuentes externas que describen sus principios, la documentación técnica que permite implementarla y los archivos propios que muestran cómo se integró. Los reglamentos y publicaciones institucionales se emplean para delimitar el problema; los estándares y artículos científicos permiten comparar enfoques; los manuales de fabricantes y de software ayudan a establecer contratos de datos y restricciones; el SLX, los scripts, los notebooks y los registros son la evidencia primaria del desarrollo. Las referencias de investigación ampliadas se enumeran en el Marco teórico.

| Eje de investigación | Preguntas que orientan el desarrollo | Fuentes y métodos de contraste | Decisión y producto del proyecto |
|---|---|---|---|
| Seguridad vial e infracciones | ¿Qué incumplimientos son relevantes y medibles? ¿Qué riesgos se relacionan con la falta de experiencia? | Reglamento CDMX, SSC, SEMOVI, OMS, NHTSA; matriz de relevancia y viabilidad | Escenarios delimitados, reglas de operación y criterios de evaluación. |
| Automatización y ADAS | ¿Quién mantiene autoridad? ¿Cómo se distingue una alerta de una intervención? | SAE J3016, ISA, AEB, LKA, literatura de control compartido | Arquitectura de asistencia longitudinal y lateral, selección manual/ADAS. |
| Percepción | ¿Cómo identificar objetos pequeños y convertirlos en señales de control? | CNN, YOLOv8, ONNX, CUDA, óptica RGB-D, IoU, precisión, recall y mAP | Dataset etiquetado, entrenamiento, servidor y matriz de detección. |
| Localización | ¿Cómo estimar movimiento y manejar bifurcaciones? ¿Cómo medir la deriva? | Odometría, cinemática, ICP, Huber, EKF, VICON y grafos dirigidos | Ramas wheel/gyro, ICP, EKF, mapa y asistencia de carril. |
| Predicción e interacción | ¿Qué indicios temporales muestran riesgo de incumplimiento? ¿Cómo activar la asistencia? | Clasificación supervisada, MLP, baseline, validación agrupada, ASR y prototipos a escala | Predictores, gestor de maniobras, asistente, alertas y testbed. |

### 9.2. Traducción de la investigación en decisiones de ingeniería

**Seguridad vial.** Se eligieron situaciones que podían reproducirse con una pista, elementos CAD y señales visibles. La relevancia de velocidad y semáforos se sustenta en registros de sanciones, no en una estimación de causalidad de accidentes. La condición de principiante se considera como motivación de diseño: la prueba con un conductor no valida el beneficio para toda la población objetivo.

**Automatización.** La investigación de SAE y control compartido orientó la separación entre detección, predicción, arbitraje y actuación. Se evita atribuir la certificación de nivel 2 a la existencia de dos controladores. Se estudia AEB como referente de intervención longitudinal; el prototipo reduce o corta tracción ante señalización y no implementa un freno automotriz de emergencia validado.

**Percepción.** Se seleccionó YOLOv8 para detectar instancias, en lugar de clasificar una imagen completa. El entrenamiento se realizó a partir de datos etiquetados; se midió desempeño en conjuntos separados y se exportó el grafo ONNX. La comunicación JPEG permite transferir fotogramas a un servicio GPU externo. La integración del bloque `addDepth` proporciona una distancia aproximada mediante el sensor de profundidad, con tratamiento de mediciones inválidas.

**Localización.** Se investigaron wheel, LiDAR y visual RGB-D como alternativas de estimación. Wheel utiliza encoder y giro medido; LiDAR se procesa mediante ICP point-to-line robusto. Se desarrolló un EKF con clones para asociar mediciones relativas a intervalos temporales de poses. La rama de odometría visual se encuentra deshabilitada en el SLX final. Se utilizó VICON para mapa, referencia y entrada de pose al control de carril. Se conserva esta dependencia para interpretar el alcance experimental.

**Predicción e interacción.** Los registros de conducción permiten construir ejemplos de aproximación y etiquetarlos por pasada. Las redes usan señales temporales, no una inferencia directa de la intención humana. Se compararon reglas, Random Forest y MLP; se conservaron resultados de las alternativas incluso cuando una regla superó a la red seleccionada. La voz se implementó con reconocimiento ASR, comandos delimitados y confirmaciones audibles; el volante proporciona una entrada física alternativa. No se delegan órdenes arbitrarias de conducción a un modelo generativo.

## 10. Recursos necesarios para desarrollar y reproducir el prototipo

### 10.1. Infraestructura física y equipos

| Equipo o componente | Papel en la arquitectura | Condición de preparación |
|---|---|---|
| Quanser QCar 1, escala 1:10, Jetson TX2 | Plataforma móvil y ejecución embarcada | Batería, conexión, compatibilidad QUARC y actuadores comprobados. |
| RealSense D435 | Captura RGB y profundidad | Intrínsecos, resolución, unidades y correspondencia de cámaras. |
| LiDAR 2D | Escaneos de geometría del entorno | Orientación física, rangos válidos y recepción de escaneos. |
| IMU y encoder | Odometría de movimiento y velocidad | Sesgos en reposo, escala, signos y tiempo de muestreo. |
| Motor, dirección, luces | Interfaz física de control | Límites de mando y prueba inicial con vehículo asegurado. |
| Volante con pedales y botones | Entrada del conductor | Calibración de ejes, identificación de botón y sentido de giro. |
| Sistema VICON con marcadores | Seguimiento y referencia de la pista | Volumen calibrado, cuerpo rígido y marco común. |
| PC de Simulink y estación de procesamiento GPU | Orquestación de hardware y servidores | Licencias, controladores GPU, puertos disponibles y red. |
| Micrófono y salida de audio | Comandos y avisos al conductor | Dispositivo de entrada/salida, nivel y conectividad a API. |
| Pista, señalización y bases CAD | Escenarios viales | Geometría, montaje estable y ubicación documentada. |
| Cuatro ESP32, LEDs y electrónica de semáforos | Generación independiente de estados luminosos | Firmware específico de cada pinout, alimentación y red. |
| Red Wi-Fi local | Comunicación con equipos y dispositivos | IP reales, subred, conectividad y reglas de firewall. |

Las especificaciones nominales y los componentes del vehículo se documentan en [Plataforma y pista]({{ '/docs/pista.html' | relative_url }}). La cantidad de computadoras físicas puede variar con la configuración de laboratorio: los servicios tienen roles diferenciados, no necesariamente una máquina exclusiva por proceso.

### 10.2. Herramientas de software, servicios y artefactos

| Herramienta | Tarea | Producto requerido |
|---|---|---|
| MATLAB / Simulink / QUARC | Modelado, ejecución, control, interfaz QCar y TCP | SLX final, funciones MATLAB, licencia y soporte de target. |
| Python / NumPy / SciPy / OpenCV | Visión, optimización ICP, sockets y tratamiento numérico | Entorno compatible y scripts Python. |
| ONNX Runtime GPU / CUDA / cuDNN | Ejecución del detector | ONNX exacto entrenado y versiones compatibles. |
| Roboflow / Google Colab / Ultralytics | Organización del dataset, etiquetas y entrenamiento YOLO | Dataset, clases, notebook y pesos exportados. |
| Notebooks de predicción | Segmentación de pasadas, características, modelos y métricas | CSV, normalización y pesos de redes. |
| VICON DataStream SDK | Extracción de transformaciones del cuerpo rígido | SDK, objeto configurado y calibración. |
| Matplotlib | Comparación de estimaciones | Trayectorias y registros sincronizados. |
| Groq / Whisper / sounddevice / soundfile / Edge TTS / Pygame | Captura, reconocimiento, interpretación y reproducción de voz | Credencial local, micrófono, internet y audios. |
| Autodesk Inventor | Diseño de señalización y soporte | IPT, GLB y renders. |
| Arduino IDE / ESP32 / Flask / requests | Firmware y panel de semáforos | Cuatro .ino, app.py, devices.json, plantilla, CSS y dependencias. |
| HTML / CSS / JavaScript | Control y visualización de semáforos | Interfaz del panel. |
| Git, GitHub Pages, Jekyll y Just the Docs | Documentación y entrega | Repositorio, código versionado y recursos enlazados. |

### 10.3. Dependencias de reproducción y conservación de versiones

La documentación del proyecto incluye código fuente y notebooks, pero para ejecutar el sistema se deben disponer además de los artefactos de entrenamiento y calibración correspondientes a la versión del SLX. No debe suponerse que todo archivo generado anteriormente es compatible con cualquier revisión. El checklist de reproducción distingue recursos presentes de dependencias que requieren recuperación o configuración local.

| Artefacto | Requisito de consistencia |
|---|---|
| ONNX de detección | Nombre, tipo float32, forma de entrada, salida y correspondencia de clases con Simulink. |
| `modelo_semaforos.mat` | Pesos, biases y normalización en el orden de las 13 características desplegadas. |
| Pesos de señalamientos | Mantener orden de las 12 características y parámetros incrustados en la función MATLAB. |
| `qcar_map_nodos.csv` y `qcar_map_edges.csv` | Mismo marco de VICON, columnas y unidades esperadas por cargar_mapa_qcar. |
| Registros MAT y CSV | Distinguir entrenamiento, validación general y validación de semáforos; no mezclar Mux de distinto formato. |
| Audios y credencial Groq | Recuperar los archivos MP3 requeridos; configurar variable de entorno local, no publicar secretos. |
| Configuración TCP/IP y ESP32 | IP efectivas del laboratorio y puertos compatibles; no asumir que las IP históricas continúan vigentes. |
| SLX y funciones | Conservar la versión de referencia (6) y documentar si se habilitan ramas antes deshabilitadas. |

Los pesos ONNX y MAT externos, CSV finales y audios no se verificaron como parte de la última entrega de documentación. El enlace compartido por el equipo para los CSV de entrenamiento es [carpeta de Google Drive](https://drive.google.com/drive/folders/1qg7O7QODSx36XOUMc21Gq_52xBz2Oq1c); el acceso y contenido de esa carpeta requieren comprobación por el equipo. La descarga de la documentación no sustituye estos recursos de ejecución.

## 11. Procedimiento de implementación e integración

El siguiente orden reconstruye una secuencia reproducible de desarrollo e integración; complementa las 13 actividades del cronograma sin cambiar sus fechas ni afirmar que cada operación se realizó exactamente en este orden cronológico.

<div class="met-flow"><span>Instrumentar pista</span><span>Calibrar hardware</span><span>Desarrollar percepción</span><span>Estimar pose</span><span>Entrenar predictores</span><span>Integrar control</span><span>Validar</span></div>

| Etapa | Actividades de ingeniería | Comprobación antes de avanzar |
|---|---|---|
| Preparación del laboratorio | Construir circuito, señales CAD y semáforos; configurar red; calibrar VICON | Elementos estables, control semafórico y pose externa válida. |
| Adquisición y teleoperación | Configurar QUARC, volante, RGB-D, IMU, encoder y LiDAR; comprobar signos y unidades | Movimiento manual acotado, mediciones coherentes y datos nuevos identificables. |
| Detector visual | Capturar y etiquetar imágenes, entrenar YOLOv8, validar, exportar ONNX, ejecutar servidor JPEG | Clases y cajas correctas; inferencia recibida por Simulink. |
| Distancia RGB-D | Proyectar región de caja a profundidad, filtrar valores inválidos y construir matriz 7 × 10 | Comparar distancias con referencias físicas y revisar casos sin profundidad. |
| Localización | Calibrar wheel/gyro, desarrollar ICP con Huber, comparar trayectorias, implementar EKF | Marcos y secuencias compatibles; errores y rechazos interpretables. |
| Mapa de carriles | Recorrer pista centrado, segmentar, remuestrear, fusionar nodos y exportar grafo | Continuidad, orientación, bifurcaciones y carga correcta en MATLAB. |
| Datos de conducta | Registrar aproximaciones manuales con y sin infracción; exportar MAT a CSV | Etiquetas reproducibles, grupos y variables temporales consistentes. |
| Predictores | Entrenar, comparar baselines, validar por pasada, exportar pesos y normalización | Inferencia MATLAB comparable al notebook con entradas de prueba. |
| Control longitudinal | Integrar banderas, prioridad, estados y PI; calibrar márgenes | No aumentar petición del conductor; respetar solicitudes de detención. |
| Control lateral | Implementar errores, Stanley, mezcla y tolerancias de cruce | Corrección con sentido correcto; salida limitada y comportamiento en bifurcaciones. |
| Interacción | Integrar voz, botón, heartbeat, estados y audio | Cambio de modo y respuesta a pérdida de enlace; órdenes delimitadas. |
| Integración final | Conectar selectores y basicQCarIO1; habilitar registro pertinente | Mando físico y feedback coherentes, seguridad experimental y registros legibles. |
| Validación | Ejecutar casos A/B/C y comparar resultados | Métricas con denominadores explícitos y evidencia audiovisual. |

### 11.1. Comprobaciones de integración y manejo de fallos

La interoperabilidad es una parte fundamental de la metodología: el éxito independiente de los scripts no demuestra el funcionamiento de la cadena completa. Para cada enlace se deben contrastar dimensiones, tipo de dato, orden, unidades, frecuencia, vigencia y comportamiento ante pérdida de comunicación. La visión envía 60 float32 y `addDepth` construye 70 valores; las poses usan tres doubles; el ICP relativo incluye secuencias; el asistente envía un double de modo y las alertas seis bytes. Los contratos se encuentran en [Interfaces TCP/IP y scripts]({{ '/docs/interfaces.html' | relative_url }}).

Se deben ejecutar pruebas de errores en condiciones controladas antes de utilizar un conductor: imagen vacía, detección atrasada, dato de distancia inválido, pose no actualizada, pérdida de escaneo, conexión TCP interrumpida, transcripción ambigua y conflicto entre órdenes. Estas comprobaciones constituyen recomendaciones de verificación; no se afirma haber ejecutado todos esos casos. La arquitectura incluye mecanismos de rechazo y recuperación documentados, pero el comportamiento completo depende de todas las ramas y de la dinámica física del QCar.

### 11.2. Trazabilidad entre pruebas y productos del desarrollo

| Nivel de verificación | Evidencia a conservar | Qué permite concluir |
|---|---|---|
| Componente | Parámetros, capturas de sensores, prueba de entradas/salidas | Medición o mando coherente en condiciones específicas. |
| Algoritmo | Notebook, fórmulas, pesos, versión del script y métricas | Desempeño de un modelo o método en el conjunto evaluado. |
| Interfaz | Captura Simulink, trazas TCP, forma de paquetes y pruebas de conexión | Interoperabilidad de procesos. |
| Subsistema | Videos, señales de estado y gráficas de prueba | Funcionamiento físico de una función concreta. |
| Sistema completo | Registros de vueltas, oportunidades de infracción, intervenciones y videos | Comparación descriptiva del prototipo dentro de su ODD. |

La metodología no equipara una métrica de entrenamiento alta con ausencia de infracciones en circuito. En especial, se requiere distinguir mAP de detección, F1 de predicción, RMSE de pose, latencia de actuación y tasa de infracciones. Las metas originales se conservan como criterios; las métricas obtenidas se presentan en resultados. Una futura validación con varios conductores principiantes, sesiones independientes y condiciones distintas sería necesaria para estimar generalización y efecto sobre el usuario objetivo.


## Referencias de la metodología

- Proyecto Terminal V4, Emanuel Iturbe Rebolledo y Diego Márquez Esqueda, Universidad Iberoamericana, 30 de noviembre de 2026: objetivos y alcance (pp. 6–9), justificación (p. 10), metodología y cronograma (pp. 12–13), análisis y requerimientos (pp. 14–20), testbed y arquitectura (pp. 21–24), validación (pp. 35–38).
- [SAE International, J3016_202104: Taxonomy and Definitions for Terms Related to Driving Automation Systems](https://saemobilus.sae.org/standards/j3016_202104-taxonomy-definitions-terms-related-driving-automation-systems-road-motor-vehicles), edición empleada en el proyecto.
- [NHTSA, Driver Assistance Technologies](https://www.nhtsa.gov/vehicle-safety/driver-assistance-technologies).
- [Organización Mundial de la Salud, Global status report on road safety 2023](https://www.who.int/publications/i/item/9789240086517).
- [SSC CDMX, Infracciones Fotocívicas enero–junio de 2025](https://www.ssc.cdmx.gob.mx/storage/app/media/Transito/Actualizaciones/Infracciones-Fotocivicas-062025.pdf).
- [Ultralytics, YOLO Performance Metrics](https://docs.ultralytics.com/guides/yolo-performance-metrics/).

Las referencias externas son las fuentes de consulta del proyecto; las metas, decisiones de diseño y cronograma se reconstruyeron de la documentación original. Las definiciones de métricas y los criterios de cierre son ampliaciones explicativas de esta página.
