---
layout: default
title: "Demostración y evidencias"
nav_order: 85
parent: "Reporte"
permalink: /docs/evidencias.html
---

<style>
.rep-hero{background:#193b49;color:#fff;padding:1.4rem 1.6rem;border-radius:12px;margin:1rem 0 1.5rem}.rep-hero h1{color:#fff!important;margin:.15rem 0 .5rem}.rep-hero p{color:#e4edf0;margin:.3rem 0}.rep-kicker{font-size:.75rem;font-weight:700;letter-spacing:.11em;text-transform:uppercase}.rep-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.8rem;margin:1rem 0}.rep-card{border:1px solid #cedde0;border-radius:9px;padding:1rem;background:#f8fbfb;color:#233b44}.rep-card strong{display:block;font-size:1.45rem;color:#28616b}.rep-card p{margin:.3rem 0;font-size:.86rem}.rep-note{border-left:4px solid #28616b;padding:.7rem 1rem;background:#edf5f5;color:#203a43;margin:1rem 0}.rep-limit{border-left:4px solid #b14a54;padding:.7rem 1rem;background:#fbf0f1;color:#51353c;margin:1rem 0}.rep-bar{height:1.25rem;background:#e5ebee;border-radius:5px;overflow:hidden;margin:.3rem 0 .7rem}.rep-bar span{height:100%;display:block;background:#28616b}.rep-bar.a span{background:#b14a54}.rep-media video,.rep-media img{width:100%;height:auto;border-radius:8px}.rep-media{margin:1.2rem 0}.rep-media figcaption{font-size:.85rem;color:#536871}.rep-embed{aspect-ratio:16/9;width:100%}.rep-embed iframe{width:100%;height:100%;border:0;border-radius:8px}.rep-eq{overflow-x:auto;background:#f4f8f9;padding:.5rem .8rem;border-left:3px solid #82a9ad}.rep-links a{display:inline-block;margin:.2rem .35rem .2rem 0;padding:.35rem .65rem;border:1px solid #8aa8af;border-radius:5px;font-size:.85rem;text-decoration:none}.rep-table{overflow-x:auto}@media(max-width:650px){.rep-grid{grid-template-columns:1fr}}
</style>

<div class="rep-hero"><p class="rep-kicker">Proyecto terminal · QCar 1 · IBERO</p><h1>Demostración y evidencias</h1><p>Material audiovisual original, pruebas por subsistema y conexión con los artefactos de ingeniería.</p></div>

## 1. Propósito y organización de las evidencias

El material audiovisual muestra el sistema físico, sus mandos y visualizaciones durante pruebas de laboratorio. Su objetivo es permitir la inspección cualitativa de cómo se conectan percepción, predicción, control y respuesta del vehículo. Las capturas de Simulink documentan la implementación; las gráficas de notebooks documentan experimentos computacionales. Ninguno de estos materiales reemplaza por sí solo los registros de medición necesarios para repetir el cálculo estadístico.

<div class="rep-grid"><div class="rep-card"><strong>1</strong><p>Demostración integrada alojada en YouTube</p></div><div class="rep-card"><strong>5</strong><p>Clips MP4 del equipo</p></div><div class="rep-card"><strong>20</strong><p>Capturas originales de Simulink en la galería</p></div><div class="rep-card"><strong>3</strong><p>Notebooks con resultados guardados</p></div></div>
## 2. Sistema completo: demostración principal

<div class="rep-embed"><iframe src="https://www.youtube-nocookie.com/embed/4b0sfSXmBo4" title="Demostración completa del sistema ADAS QCar 1" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>
<p><a href="https://youtu.be/4b0sfSXmBo4" target="_blank" rel="noopener">Ver demostración en YouTube</a></p>

El video enlazado por el equipo constituye la demostración general del prototipo. La arquitectura combina un QCar 1 instrumentado, un conductor mediante volante y pedales, una pista con señales físicas, procesos Python y el modelo Simulink/QUARC. El lector puede utilizar el video como punto de partida y consultar las páginas técnicas para comprender qué bloque genera cada respuesta.

| Aspecto que se busca observar | Cómo contrastarlo con la documentación |
|---|---|
| Interacción humana y movimiento físico | [Control longitudinal y lateral]({{ '/docs/control.html' | relative_url }}) |
| Percepción de señales y semáforos | [Percepción por cámara]({{ '/docs/percepcion.html' | relative_url }}) |
| Predicción y actuación | [Predictor de señalamientos]({{ '/docs/predictor-senales.html' | relative_url }}) y [predictor de semáforos]({{ '/docs/predictor-semaforos.html' | relative_url }}) |
| Cambio de modo y avisos | [Copiloto y alertas]({{ '/docs/voz-alertas.html' | relative_url }}) |
| Integración ciberfísica | [Arquitectura en Simulink]({{ '/docs/arquitectura.html' | relative_url }}) |

La reproducción depende de la disponibilidad de YouTube. No se han anotado timestamps específicos de cada maniobra porque no se ha verificado de forma exhaustiva el contenido del enlace ni su correspondencia con los registros A/B/C.

## 3. Interfaz conductor–vehículo y luces

<figure class="rep-media"><video controls playsinline preload="none" poster="{{ '/assets/videos/direccionales.jpg' | relative_url }}" aria-label="Direccionales del QCar"><source src="{{ '/assets/videos/direccionales.mp4' | relative_url }}" type="video/mp4">Tu navegador no admite el video HTML5.</video><figcaption><strong>Direccionales del QCar</strong> · 26.6 s. Prueba editada a velocidad 2×. <a href="{{ '/assets/videos/direccionales.mp4' | relative_url }}" target="_blank" rel="noopener">Abrir MP4</a> · <a href="{{ '/assets/videos/direccionales.mp4' | relative_url }}" download>Descargar video</a>.</figcaption></figure>

**Qué observar.** La relación visible entre el accionamiento del volante y los indicadores físicos.

**Alcance.** La edición acelera el movimiento; no puede usarse para calcular tiempos de activación originales. Una prueba de luces no cuantifica por sí misma la exactitud de las órdenes de voz ni la eficacia de frenado.

**Implementación relacionada.** [Control y actuadores]({{ '/docs/control.html' | relative_url }})

<figure class="rep-media"><a href="{{ '/assets/capturas/15-qcar-io.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/15-qcar-io.png' | relative_url }}" alt="Arbitraje y bloque de interfaz física"></a><figcaption>Captura original: selección manual/ADAS y agrupación de órdenes para el bloque basicQCarIO1.</figcaption></figure>
El bloque de hardware recibe la orden final de motor y dirección, junto con el vector de indicadores. Los tres selectores usan `modo_final > 0.5`. La interfaz física devuelve corriente, tensión, velocidad del motor y encoder; estas variables permiten, con registro apropiado, medir la relación entre la orden y la respuesta.

## 4. Percepción del entorno

<figure class="rep-media"><video controls playsinline preload="none" poster="{{ '/assets/videos/deteccion-senales.jpg' | relative_url }}" aria-label="Reconocimiento de señales y semáforos"><source src="{{ '/assets/videos/deteccion-senales.mp4' | relative_url }}" type="video/mp4">Tu navegador no admite el video HTML5.</video><figcaption><strong>Reconocimiento de señales y semáforos</strong> · 26.8 s. Demostración resumida de percepción. <a href="{{ '/assets/videos/deteccion-senales.mp4' | relative_url }}" target="_blank" rel="noopener">Abrir MP4</a> · <a href="{{ '/assets/videos/deteccion-senales.mp4' | relative_url }}" download>Descargar video</a>.</figcaption></figure>

**Qué observar.** Las cajas, clases y cambios de detección durante la aproximación a los elementos de la pista.

**Alcance.** La selección de ejemplos no representa todas las condiciones de iluminación, distancias ni curvas. No se estima mAP a partir del clip.

**Implementación relacionada.** [Percepción RGB-D]({{ '/docs/percepcion.html' | relative_url }})

<figure class="rep-media"><a href="{{ '/assets/capturas/02-deteccion-distancia.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/02-deteccion-distancia.png' | relative_url }}" alt="Detección y adición de distancia en Simulink"></a><figcaption>Captura original del subsistema que reúne inferencia visual y profundidad para producir matrix_detection.</figcaption></figure>
La inferencia devuelve hasta diez objetos, cada uno descrito por clase, confianza y caja delimitadora. Simulink agrega distancia mediante profundidad RGB-D. La matriz final de 7 × 10 se comparte con los predictores y el limitador de velocidad. Para validar este flujo cuantitativamente se necesita la secuencia completa de detecciones, el tiempo de captura y una referencia independiente de clase/distancia.

## 5. Localización y fusión sensorial

<figure class="rep-media"><video controls playsinline preload="none" poster="{{ '/assets/videos/cuatro-trayectorias.jpg' | relative_url }}" aria-label="Cuatro trayectorias"><source src="{{ '/assets/videos/cuatro-trayectorias.mp4' | relative_url }}" type="video/mp4">Tu navegador no admite el video HTML5.</video><figcaption><strong>Cuatro trayectorias</strong> · 73.9 s. Visualización individual de VICON, LiDAR, Wheel y EKF. <a href="{{ '/assets/videos/cuatro-trayectorias.mp4' | relative_url }}" target="_blank" rel="noopener">Abrir MP4</a> · <a href="{{ '/assets/videos/cuatro-trayectorias.mp4' | relative_url }}" download>Descargar video</a>.</figcaption></figure>

**Qué observar.** La forma de cada trayectoria, su continuidad, la orientación del recorrido y posibles discrepancias de origen.

**Alcance.** No se deben comparar gráficas con ejes u orígenes distintos sin alineación. La presencia de cuatro estimaciones no implica que las cuatro realimenten el controlador lateral.

**Implementación relacionada.** [Fusión sensorial]({{ '/docs/localizacion.html' | relative_url }})

<figure class="rep-media"><video controls playsinline preload="none" poster="{{ '/assets/videos/trayectorias-superpuestas.jpg' | relative_url }}" aria-label="Trayectorias superpuestas"><source src="{{ '/assets/videos/trayectorias-superpuestas.mp4' | relative_url }}" type="video/mp4">Tu navegador no admite el video HTML5.</video><figcaption><strong>Trayectorias superpuestas</strong> · 73.9 s. Comparación XY y errores visualizados respecto a VICON. <a href="{{ '/assets/videos/trayectorias-superpuestas.mp4' | relative_url }}" target="_blank" rel="noopener">Abrir MP4</a> · <a href="{{ '/assets/videos/trayectorias-superpuestas.mp4' | relative_url }}" download>Descargar video</a>.</figcaption></figure>

**Qué observar.** El desacuerdo entre estimaciones y referencia durante el recorrido, así como la evolución visual del error.

**Alcance.** La gráfica permite inspección cualitativa; sin los CSV no se reproduce un RMSE ni se determina estadísticamente qué método es mejor.

**Implementación relacionada.** [VICON y mapa de la pista]({{ '/docs/localizacion-mapa.html' | relative_url }})

<figure class="rep-media"><a href="{{ '/assets/capturas/19-ekf-interno.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/19-ekf-interno.png' | relative_url }}" alt="Función EKF y comunicación de la pose"></a><figcaption>Captura original: función ekf_fusion, salidas de diagnóstico y envío de pose por TCP.</figcaption></figure>
El comparador de odometrías recibe estimaciones producidas por otros módulos. No genera las poses por sí mismo. En la revisión (6) del modelo, el control de carril recibe VICON de forma directa; el EKF se evalúa en su rama de estimación.

## 6. Grabación original del recorrido

<figure class="rep-media"><video controls playsinline preload="none" poster="{{ '/assets/videos/recorrido-original.jpg' | relative_url }}" aria-label="Registro original de percepción"><source src="{{ '/assets/videos/recorrido-original.mp4' | relative_url }}" type="video/mp4">Tu navegador no admite el video HTML5.</video><figcaption><strong>Registro original de percepción</strong> · 8 min 11 s. Recorrido prolongado, sin recortes añadidos en la actualización de la página. <a href="{{ '/assets/videos/recorrido-original.mp4' | relative_url }}" target="_blank" rel="noopener">Abrir MP4</a> · <a href="{{ '/assets/videos/recorrido-original.mp4' | relative_url }}" download>Descargar video</a>.</figcaption></figure>

**Qué observar.** La variación del reconocimiento a lo largo de un recorrido más extenso y las situaciones de aparición, pérdida o cambio de clase.

**Alcance.** El material fue distribuido en MP4 y algunos clips se recomprimieron para GitHub. No sustituye el registro temporal original ni permite asegurar que pertenece a una vuelta específica A/B/C sin metadatos.

**Implementación relacionada.** [Datos y entrenamiento]({{ '/docs/datos-y-deteccion.html' | relative_url }})


## 7. Evidencia complementaria de la integración

<figure class="rep-media"><a href="{{ '/assets/capturas/04-adas-final.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/04-adas-final.png' | relative_url }}" alt="Integración de los bloques de predicción y control"></a><figcaption>Captura original: predictores de señalamientos y semáforos, gestor de maniobras, limitador PI y alertas.</figcaption></figure><figure class="rep-media"><a href="{{ '/assets/capturas/05-adas-carril.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/05-adas-carril.png' | relative_url }}" alt="Control lateral y referencia VICON"></a><figcaption>Captura original: adas_carril recibe giro humano, pose VICON, velocidad, marcha y MAPA_QCAR.</figcaption></figure><figure class="rep-media"><a href="{{ '/assets/capturas/08-asistente-conductor.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/08-asistente-conductor.png' | relative_url }}" alt="Asistente y generación de alertas"></a><figcaption>Captura original: gestor de modo y estados de alerta; la entrada lateral está deshabilitada en esta configuración.</figcaption></figure>
| Evidencia adicional | Acceso |
|---|---|
| Pista física, modelos CAD, hardware QCar y panel ESP32 | [Plataforma y pista]({{ '/docs/pista.html' | relative_url }}) |
| 20 capturas del modelo | [Galería]({{ '/docs/capturas-simulink.html' | relative_url }}) |
| Gráficas, datasets y notebooks | [Datos y entrenamiento]({{ '/docs/datos-y-deteccion.html' | relative_url }}) |
| Métricas y conteos reportados | [Pruebas, resultados y límites]({{ '/docs/evaluacion.html' | relative_url }}) |
| Archivos fuente y dependencias | [Anexos y referencias]({{ '/docs/fuentes.html' | relative_url }}) |

## 8. Matriz de cobertura experimental

| Función | Material disponible | Qué falta para verificación cuantitativa |
|---|---|---|
| Detección visual | Video resumido, recorrido, notebook | Ground truth temporal y prueba física por distancia/clase |
| Estimación de distancia | Captura del bloque RGB-D | Distancias medidas independientemente, MAE y error por rango |
| Predicción de conducta | Notebooks, captura ADAS y resumen de pruebas | Trazas completas por pasada, falsos positivos y negativos |
| Alto y semáforo | Conteos reportados y demostración general | MAT y geometría de cruce; exclusiones y causas de fallo |
| Limitación de velocidad | Bloque PI, código y arquitectura | Gráficas velocidad vs referencia y tiempo en exceso |
| Asistencia lateral | Bloque de carril, video general, mapa | Error lateral por tramo y conteo de invasiones A/B/C |
| Odometría y EKF | Dos videos de trayectorias y código | CSV sincronizados, RMSE/MAE por vuelta |
| Voz y modos | Código, captura del asistente, métricas reportadas | Registro por intento y confirmación de cambio de modo |
| Direccionales | Video de prueba y bloque I/O | Registro temporal de orden y luz física |
| Semáforos de infraestructura | Capturas del panel y código | Prueba de conectividad con los cuatro ESP32 activos |

## 9. Recomendaciones para archivar futuras pruebas

Se propone identificar cada video y log con un código común de sesión, condición A/B/C y número de vuelta. Debe registrarse si el video está editado, acelerado o recomprimido, además de la versión del firmware, SLX y modelos. Las grabaciones de personas deben compartirse con su autorización y sin información privada innecesaria. Las grabaciones de fallos son tan útiles para la investigación como las demostraciones exitosas.

La documentación no presenta diapositivas completas como evidencias. Los videos, capturas originales y resultados de notebooks son los recursos principales; las cifras de la presentación se atribuyen al informe final en el capítulo de evaluación.
