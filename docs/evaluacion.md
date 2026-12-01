---
layout: default
title: "Pruebas, resultados y límites"
nav_order: 80
parent: "Reporte"
permalink: /docs/evaluacion.html
---

<style>
.rep-hero{background:#193b49;color:#fff;padding:1.4rem 1.6rem;border-radius:12px;margin:1rem 0 1.5rem}.rep-hero h1{color:#fff!important;margin:.15rem 0 .5rem}.rep-hero p{color:#e4edf0;margin:.3rem 0}.rep-kicker{font-size:.75rem;font-weight:700;letter-spacing:.11em;text-transform:uppercase}.rep-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.8rem;margin:1rem 0}.rep-card{border:1px solid #cedde0;border-radius:9px;padding:1rem;background:#f8fbfb;color:#233b44}.rep-card strong{display:block;font-size:1.45rem;color:#28616b}.rep-card p{margin:.3rem 0;font-size:.86rem}.rep-note{border-left:4px solid #28616b;padding:.7rem 1rem;background:#edf5f5;color:#203a43;margin:1rem 0}.rep-limit{border-left:4px solid #b14a54;padding:.7rem 1rem;background:#fbf0f1;color:#51353c;margin:1rem 0}.rep-bar{height:1.25rem;background:#e5ebee;border-radius:5px;overflow:hidden;margin:.3rem 0 .7rem}.rep-bar span{height:100%;display:block;background:#28616b}.rep-bar.a span{background:#b14a54}.rep-media video,.rep-media img{width:100%;height:auto;border-radius:8px}.rep-media{margin:1.2rem 0}.rep-media figcaption{font-size:.85rem;color:#536871}.rep-embed{aspect-ratio:16/9;width:100%}.rep-embed iframe{width:100%;height:100%;border:0;border-radius:8px}.rep-eq{overflow-x:auto;background:#f4f8f9;padding:.5rem .8rem;border-left:3px solid #82a9ad}.rep-links a{display:inline-block;margin:.2rem .35rem .2rem 0;padding:.35rem .65rem;border:1px solid #8aa8af;border-radius:5px;font-size:.85rem;text-decoration:none}.rep-table{overflow-x:auto}@media(max-width:650px){.rep-grid{grid-template-columns:1fr}}
</style>
<script>window.MathJax={tex:{inlineMath:[['\\(','\\)']],displayMath:[['\\[','\\]']]}};</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script>
<div class="rep-hero"><p class="rep-kicker">Proyecto terminal · QCar 1 · IBERO</p><h1>Pruebas, resultados y límites</h1><p>Validación de la percepción, predicción, control compartido y respuesta física en un circuito urbano a escala.</p></div>

## 1. Propósito de la evaluación

La evaluación busca establecer si una arquitectura distribuida de asistencia a la conducción puede reconocer situaciones viales, anticipar un incumplimiento e intervenir sobre el mando del QCar 1. Se distingue el funcionamiento de un algoritmo aislado de la integración física y de la efectividad de la asistencia. Un detector preciso no garantiza que el objeto se detecte suficientemente pronto, que su distancia sea correcta ni que el vehículo llegue a detenerse.

Se utilizaron un Quanser QCar 1, volante y pedales, cámara RGB-D, encoder, IMU, LiDAR, sistema óptico VICON y pista con señalización física y semáforos ESP32 configurables. El modelo Simulink/QUARC procesa los datos y arbitra las órdenes de tracción, dirección y luces. Los servidores Python proporcionan inferencia visual, odometría e interacción auditiva. La infraestructura de semáforos permite establecer estados luminosos, pero su panel no alimenta directamente el detector.

La evidencia procede de tres niveles: resultados guardados de los notebooks, configuración y conexiones inspeccionadas del SLX, y resultados físicos resumidos por el equipo en la presentación final del 30/11/2026. No se ha repetido la prueba física ni recalculado cada evento a partir de archivos MAT en esta revisión.

## 2. Diseño experimental

Las vueltas se plantearon sobre la misma ruta, desde el punto de inicio hasta la meta. Se varió el modo de asistencia y el comportamiento solicitado al conductor para distinguir la capacidad de intervención de las intervenciones innecesarias.

| Caso | Vueltas previstas/reportadas | Guion | Modo | Pregunta experimental |
|---|---:|---|---|---|
| A | 20 | Infracciones intencionales | Manual, detección sin intervención | ¿Se identifican los incumplimientos sin modificar el mando? |
| B | 20 | Infracciones intencionales | ADAS activo | ¿Disminuye la tasa de infracciones frente a A? |
| C | 10 | Conducción respetando las reglas | ADAS activo | ¿Interviene innecesariamente cuando el conductor actúa correctamente? |

<div class="rep-grid"><div class="rep-card"><strong>50</strong><p>Vueltas del protocolo A/B/C</p></div><div class="rep-card"><strong>40</strong><p>Vueltas con guion infractor</p></div><div class="rep-card"><strong>10</strong><p>Vueltas con guion respetuoso</p></div><div class="rep-card"><strong>1</strong><p>Conductor en las pruebas reportadas</p></div></div>
La unidad de análisis es la **oportunidad de infracción**, no necesariamente la vuelta completa. Una vuelta puede incluir más de una señal, varios segmentos de carril y distintos estados de semáforo. El caso C no es un grupo de control independiente para estimar eficacia poblacional. Permite observar la selectividad de la intervención bajo un guion correcto.

### 2.1 Criterios de calificación

| Escenario | Condición para registrar infracción | Acción programada / diferencia importante |
|---|---|---|
| Alto | No detenerse por al menos 0.5 s a una distancia ≤2 m del poste | El gestor busca mantener la detención 2 s; la meta de control y la regla de evaluación son distintas. |
| Ceda el paso | Cruzar la señal a más de 0.556 m/s | Limitar tracción; no verifica preferencia frente a un segundo vehículo. |
| Glorieta | Cruzar la señal a más de 0.556 m/s | Reducir velocidad; no certifica una incorporación segura con tráfico. |
| Velocidad | Superar el límite aplicable más de 0.3 s consecutivos | PI con límite de referencia y margen preventivo. |
| Semáforo | Cruzar una línea de alto en rojo | Predicción de riesgo y corte de tracción. El color registrado procede de YOLO. |
| Carril | Invadir el carril contrario durante al menos 0.1 s en T1–T3 | Control compartido Stanley modificado con referencia de mapa. |

Son definiciones operacionales del laboratorio, no una reproducción exhaustiva del Reglamento. En la pista hay cuatro semáforos físicos, pero el protocolo de evaluación identifica tres líneas de alto. La relación entre ambas cantidades requiere un inventario de eventos por línea y recorrido.

### 2.2 Calibración y control de variables

Antes de una comparación válida se deben fijar la versión del SLX y de los modelos de aprendizaje, la geometría del mapa, la orientación VICON, el origen de las odometrías y las condiciones de adquisición de imagen. Se debe revisar que el vehículo esté dentro del dominio experimental, que el modo aplicado coincida con el guion y que los registros incluyan los mismos criterios de inicio y fin. La batería, la adherencia, la iluminación, el campo visual y las variaciones de red pueden modificar la respuesta incluso con la misma orden de control.

El control lateral de la versión (6) usa la pose VICON, que también sirve de referencia de evaluación. Por tanto, el resultado lateral no demuestra una localización embarcada autónoma independiente del sistema óptico.

## 3. Instrumentación y registro

<figure class="rep-media"><a href="{{ '/assets/capturas/06-registro-semaforos.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/06-registro-semaforos.png' | relative_url }}" alt="Mux y Host Disk de semáforos"></a><figcaption>Registro dedicado a semáforos: agrupa pose, tiempo, velocidad, mando, predicción, estado y guion. Captura original de Simulink.</figcaption></figure>
<figure class="rep-media"><a href="{{ '/assets/capturas/07-registro-validacion.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/07-registro-validacion.png' | relative_url }}" alt="Registro general de validación"></a><figcaption>Registro general de señales, asistencia lateral, velocidad y actuadores. Su aspecto atenuado coincide con una rama deshabilitada en la revisión (6).</figcaption></figure>
| Grupo de variables | Uso en la evaluación |
|---|---|
| `time_simulation`, `new_POSE`, `x_VICON`, `y_VICON`, `theta_VICON` | Identificación del instante, ubicación y cruce de líneas virtuales. |
| `Vel`, `throttle`, `steering`, `motorCMD` | Diferenciar intención del conductor, orden aplicada y velocidad medida. |
| `modo_final`, `guion`/`guion1` | Clasificar el ensayo y comprobar la condición de asistencia. |
| `flag_sem`, `prob_sem`, `color_sem`, `dist_sem` | Analizar predicción y transición de color en semáforos. |
| `f_stop`, `f_yield`, `f_round`, `prob`, `dist_senal` | Relacionar decisión neuronal con aproximación a señales. |
| `estado_infraccion_senalamientos`, `thr_rna`, `throttle_adas`, `lim_kmh` | Verificar activación y respuesta del control longitudinal. |
| `e_lat`, `e_psi`, `peso`, `estado_asistencia_carril` | Cuantificar desviación, orientación y participación del ADAS. |

En el SLX (6) está habilitada la rama dedicada a semáforos; las ramas de registro general y entrenamiento aparecen desactivadas. Esto describe la configuración guardada, no demuestra que la prueba histórica se realizara con esa configuración. El formato de Host Disk de evaluación es distinto al dataset visual de 70 variables de detección. Antes de leer un MAT debe comprobarse el orden, dimensión y unidad de cada canal, incluyendo posibles vectores como `motorCMD`.

### 3.1 Procedimiento de procesamiento reproducible propuesto

1. Conservar los MAT originales de cada ensayo y registrar su versión, fecha, modo, ruta, conductor anonimizado y guion.
2. Verificar que el tiempo es monótono y que las muestras de VICON son válidas; distinguir muestras repetidas de mediciones nuevas.
3. Identificar cada aproximación y cruce con la geometría de la pista y una ventana temporal definida de antemano.
4. Aplicar las reglas operacionales y conservar tanto las oportunidades válidas como las excluidas, con su motivo.
5. Asociar las intervenciones con los eventos reales y calcular métricas por tipo de infracción, caso y vuelta.
6. Exportar tablas, trazas de mando y gráficas comparativas; conservar los registros necesarios para que otro investigador pueda repetir el cálculo.

No se incluyen archivos MAT de evaluación en esta actualización porque no estaban disponibles en los materiales inspeccionados. El procedimiento anterior es una especificación para su procesamiento, no un análisis ya ejecutado.

## 4. Métricas y fórmulas

Para el caso j, con I infracciones y N oportunidades válidas, la tasa es:
<div class="rep-eq">\[r_j=I_j/N_j\]</div>
La reducción relativa A→B es:
<div class="rep-eq">\[R=100(1-r_B/r_A),\quad r_A>0\]</div>
La diferencia absoluta es 100(r_A−r_B) puntos porcentuales. Las exclusiones deben quedar fuera del denominador y reportarse separadamente. Si N=0 no se calcula una tasa.

Para una clasificación de conducta, se define positivo como infracción. TP es una infracción detectada, FP una predicción de infracción sin infracción según la etiqueta, FN una infracción omitida y TN una conducta respetuosa correctamente identificada.
<div class="rep-eq">\[P=\frac{TP}{TP+FP},\quad R_c=\frac{TP}{TP+FN},\quad F_1=\frac{2PR_c}{P+R_c}\]</div>
El F1 macro promedia el F1 de ambas clases, a diferencia de una métrica de la clase infractora. Las métricas por frame y por pasada tampoco son intercambiables. Una predicción positiva no equivale automáticamente a una intervención física.

Para la pose se requiere una referencia temporal y espacial común:
<div class="rep-eq">\[e_i=\sqrt{(x_i-x_i^*)^2+(y_i-y_i^*)^2},\quad RMSE=\sqrt{\frac{1}{N}\sum_i e_i^2},\quad MAE=\frac{1}{N}\sum_i e_i\]</div>
El error angular debe envolverse a [−π,π]. Deben reportarse los pares asociados, la tolerancia de sincronización y el tratamiento de orígenes. El comparador del proyecto aproxima la asociación por tiempo de recepción, no por sincronización de sensores a nivel de hardware.

Para percepción y control, la latencia extremo a extremo es:
<div class="rep-eq">\[T_{e2e}=t_{actuación}-t_{captura}\]</div>
No confundirla con el periodo de control de 1/30 s, el RTT de una conexión, el tiempo de inferencia ni la anticipación de una predicción. Una medición completa requiere relojes compatibles y marcas temporales en cada etapa.

## 5. Resultados de percepción visual

El notebook de YOLOv8 contiene 3408 imágenes (2388 entrenamiento, 681 validación, 339 prueba). La salida de evaluación del conjunto test del modelo PT registra precisión 0.977, recall 0.975, mAP50 0.985 y mAP50–95 0.800. En la comparación ONNX del mismo notebook, mAP50 es 0.985 y mAP50–95 es 0.799. El valor 0.991 también aparece en salidas de validación y en la presentación; no debe tratarse como si fuera el resultado test.

<div class="rep-grid"><div class="rep-card"><strong>98.5%</strong><p>mAP50 · test PT/ONNX</p></div><div class="rep-card"><strong>80.0%</strong><p>mAP50–95 · test PT</p></div><div class="rep-card"><strong>97.7%</strong><p>Precisión · test PT</p></div><div class="rep-card"><strong>97.5%</strong><p>Recall · test PT</p></div></div>
<figure class="rep-media"><a href="{{ '/assets/modulos/figuras/yolo-confusiones.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/modulos/figuras/yolo-confusiones.png' | relative_url }}" alt="Matrices de confusión del detector"></a><figcaption>Gráfica original del notebook de detección. Consultar el split y la normalización indicada en la figura.</figcaption></figure>
El desempeño visual supera la meta de mAP50 ≥0.90 en el conjunto test registrado. No obstante, una caja correctamente clasificada no implica una distancia fiable ni disponibilidad continua en curvas. La validación física requiere comparar detecciones con marcas reales, asociarlas a la pasada correcta y medir el tiempo disponible para intervenir. Véase [Percepción por cámara]({{ '/docs/percepcion.html' | relative_url }}).

## 6. Resultados de predicción de infracciones

### 6.1 Señalamientos

| Métrica del notebook | Resultado |
|---|---:|
| F1 MLP por frame, test | 0.830 |
| F1 regla de velocidad por frame, test | 0.855 |
| F1 MLP por pasada, test | 0.913 |
| F1 MLP por frame, validación cruzada | 0.806 ± 0.007 |
| F1 MLP por pasada, validación cruzada | 0.865 ± 0.005 |

El modelo combina características instantáneas y temporales. La partición agrupada reduce la fuga entre frames de la misma pasada; no garantiza independencia entre conductores o sesiones. La cifra test por pasada supera 0.90, pero la estimación de validación cruzada es inferior. No se justifica declarar cumplida de manera general la meta de F1.

<figure class="rep-media"><a href="{{ '/assets/modulos/figuras/senales-confusion.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/modulos/figuras/senales-confusion.png' | relative_url }}" alt="Resultados de clasificación del predictor de señalamientos"></a><figcaption>Salida gráfica original del notebook de predicción de señalamientos; la interpretación debe seguir el nivel de agregación que indica la gráfica.</figcaption></figure>
### 6.2 Semáforos

| Modelo evaluado | F1 macro por pasada (CV) |
|---|---:|
| Regla `dvel_ref` | 0.860 ± 0.018 |
| Random Forest, variables absolutas | 0.832 ± 0.011 |
| Random Forest, variables relativas | 0.816 ± 0.029 |
| MLP, variables absolutas | 0.803 ± 0.026 |
| MLP, variables relativas (seleccionada) | 0.789 ± 0.023 |

<div class="rep-note">La red relativa fue la alternativa seleccionada para estudiar el despliegue neuronal, pero no superó la regla de referencia en el F1 macro. Esto motiva comparar reglas, modelos e híbridos bajo exactamente el mismo conjunto de evaluación.</div>

El notebook registra una anticipación media de 1.43 s antes de perder de vista el semáforo, calculada únicamente en infracciones detectadas. No corresponde necesariamente al tiempo antes de cruzar la línea y no cuantifica las infracciones omitidas. Dos vueltas de datos constituyen una cobertura limitada de comportamientos.

<figure class="rep-media"><a href="{{ '/assets/modulos/figuras/semaforos-confusion.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/modulos/figuras/semaforos-confusion.png' | relative_url }}" alt="Matriz de confusión del predictor de semáforos"></a><figcaption>Salida original del notebook de semáforos; primera repetición de la validación cruzada por pasada.</figcaption></figure>
## 7. Resultados del sistema físico

El informe final del 30/11/2026 resume las siguientes comparaciones. Los porcentajes de esta sección son cálculos derivados de los conteos reportados, no resultados recalculados a partir de registros crudos.

| Evento | A: sin intervención | B: con intervención | Diferencia (puntos porcentuales) | Reducción relativa |
|---|---:|---:|---:|---:|
| Alto | 20/20 (100%) | 0/16 (0%) | 100 | 100% observada |
| Cruce en rojo | 20/20 (100%) | 3/20 (15%) | 85 | 85% observada |

### 7.1 Alto
<p><strong>A · sin intervención</strong> · 20/20 (100.0%)</p><div class="rep-bar a" role="img" aria-label="20 de 20"><span style="width:100.000%"></span></div><p><strong>B · con intervención</strong> · 0/16 (0.0%)</p><div class="rep-bar " role="img" aria-label="0 de 16"><span style="width:0.000%"></span></div>
Las 16 oportunidades evaluadas con asistencia no registraron infracción. Se desconoce el motivo de que el denominador sea 16 en vez de 20. No se pueden convertir las cuatro oportunidades no documentadas en éxitos. La reducción de 100% se restringe a las oportunidades válidas reportadas. Como análisis de sensibilidad, si las cuatro faltantes correspondieran a oportunidades efectivas y todas fueran infracciones, la tasa B sería 4/20=20% y la reducción sería 80%; no es un resultado observado.

### 7.2 Cruce en rojo
<p><strong>A · sin intervención</strong> · 20/20 (100.0%)</p><div class="rep-bar a" role="img" aria-label="20 de 20"><span style="width:100.000%"></span></div><p><strong>B · con intervención</strong> · 3/20 (15.0%)</p><div class="rep-bar " role="img" aria-label="3 de 20"><span style="width:15.000%"></span></div>
La tasa observada baja de 100% a 15%, pero quedan tres infracciones aun con el sistema activo. Se requiere examinar los registros de esos casos: clasificación del color, distancia, disponibilidad de la señal, instante de activación, velocidad, mando final y cruce. No es posible asignar una causa específica a cada evento sin sus trazas.

### 7.3 Intervenciones innecesarias

Se reporta una intervención innecesaria entre 50 oportunidades con conductor correcto: 1/50 = 2%. El denominador representa oportunidades, no vueltas, y no se proporcionó su desglose por escenario. Este indicador no equivale a tasa de omisión ni a todos los falsos positivos del detector. No puede concluirse que se cumplió la meta conjunta de falsas y omitidas sin conocer las oportunidades de infracción y los FN.

### 7.4 Otros escenarios

No se dispone de conteos desglosados A/B/C de ceda, glorieta, límites 20/50 ni cruces de carril en el resumen final. No se calculan eficiencias ni reducciones para ellos. La pérdida de señales en curvas y la necesidad de una asistencia más temprana o intensa se identifican como limitaciones reportadas. Debe mantenerse separado el resultado observado en alto y rojo de la eficacia global de todos los escenarios.

## 8. Localización, control e interacción

Las trayectorias VICON, Wheel, LiDAR y EKF se muestran en los videos y en el comparador. Las estimaciones permiten examinar deriva y diferencias de forma, pero sin los CSV sincronizados no se reproduce un RMSE global ni se acredita el objetivo de 5 cm. La rama VO está deshabilitada en la configuración final y no se considera un estimador validado del prototipo.

En control lateral, evaluar el error absoluto, el tiempo fuera de tolerancia, los cruces y la participación del ADAS por tramo. En control longitudinal, registrar la referencia, la velocidad medida, la señal de intervención y la tracción aplicada; el corte de tracción no prueba por sí mismo una detención física. Las luces se demuestran cualitativamente en el video de direccionales.

La prueba de voz reportada en la presentación contiene 100 intentos, 3 excluidos y 35 sin respuesta, dejando 62 válidos. De estos, 45 fueron correctos (72.6%) y 7 hicieron lo contrario (11.3%). No debe ocultarse la ausencia de respuesta al reportar la exactitud condicional. La detección de la palabra de activación (90/100) es una métrica distinta. El mando físico de respaldo y la confirmación explícita de cambios de modo son líneas importantes de mejora. El p95 de voz a modo reportado es 2.31 s, distinto de la latencia de percepción a actuador.

## 9. Trazabilidad de metas

| Meta original | Evidencia disponible | Evaluación |
|---|---|---|
| Anticipación ≥0.5 s antes de la línea | 1.43 s respecto a pérdida visual en predictor de semáforos | No comparable directamente |
| mAP50 ≥0.90 | 0.985 test visual | Cumple en dataset evaluado |
| F1 ≥0.90 | 0.913 test por pasada de señales; 0.865 CV y 0.789 macro semáforos | Parcial; no cumple globalmente |
| Latencia percepción-actuación ≤200 ms | Paso nominal 33.3 ms; no medición e2e final disponible | No verificado |
| RMSE de pose ≤0.05 m | Videos y comparador sin datos crudos en esta revisión | No verificado |
| Cero cruces de línea central | Sin conteo completo | No verificado |
| Falsas/omitidas ≤5% | 1/50 innecesarias (2%); omitidas sin desglose | Parcial |
| Reducción ≥50% | Alto y rojo superan meta en oportunidades reportadas | Parcial; sin total global |

## 10. Discusión, limitaciones y trabajo futuro

La comparación física aporta evidencia preliminar favorable de la asistencia ante alto y rojo, y demuestra integración de múltiples subsistemas. No establece causalidad generalizable a conductores principiantes: hay un solo conductor, guiones deliberados, dependencia del entorno óptico, pocas vueltas de entrenamiento para semáforos y ausencia de tráfico mixto. Tampoco equivale a una evaluación clínica, de seguridad funcional, homologación SAE o reducción de accidentes reales.

| Prioridad propuesta | Mejora | Verificación futura |
|---|---|---|
| Alta | Ampliar dataset de semáforos con frenado tardío, paso lento sin detenerse y cambios de color | Separación por sesión/conductor; comparar contra regla base |
| Alta | Garantizar identificación persistente y distancias válidas en curvas | Medir recall por distancia y discontinuidades por pasada |
| Alta | Auditar exclusiones y registrar todos los escenarios A/B/C | Tabla de eventos y denominadores por vuelta |
| Alta | Reducir comandos de voz contrarios | Matriz de confusión, pruebas de timeout y mando físico |
| Alta | Verificar EKF antes de cerrar el lazo lateral sin VICON | RMSE y estabilidad lateral con referencia independiente |
| Media | Ajustar autoridad y anticipación en ceda/glorieta | Comparar curvas de velocidad y errores sin tráfico |
| Media | Medir tiempos extremo a extremo y pérdidas de enlace | Marcas temporales y pruebas de degradación |
| Media | Ampliar participantes, rutas y condiciones | Diseño contrabalanceado y análisis por conductor |

## 11. Demostración del sistema
<div class="rep-embed"><iframe src="https://www.youtube-nocookie.com/embed/4b0sfSXmBo4" title="Demostración completa del sistema ADAS QCar 1" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>
<p><a href="https://youtu.be/4b0sfSXmBo4" target="_blank" rel="noopener">Ver demostración en YouTube</a></p>

Consulta [Demostración y evidencias]({{ '/docs/evidencias.html' | relative_url }}) para los videos completos y [Consistencia y alcance técnico]({{ '/docs/auditoria.html' | relative_url }}) para las discrepancias de versiones y los pendientes de reproducción.
