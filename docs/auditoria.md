---
layout: default
title: "Consistencia y alcance técnico"
nav_order: 86
parent: "Reporte"
permalink: /docs/auditoria.html
---

<style>
.rep-hero{background:#193b49;color:#fff;padding:1.4rem 1.6rem;border-radius:12px;margin:1rem 0 1.5rem}.rep-hero h1{color:#fff!important;margin:.15rem 0 .5rem}.rep-hero p{color:#e4edf0;margin:.3rem 0}.rep-kicker{font-size:.75rem;font-weight:700;letter-spacing:.11em;text-transform:uppercase}.rep-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.8rem;margin:1rem 0}.rep-card{border:1px solid #cedde0;border-radius:9px;padding:1rem;background:#f8fbfb;color:#233b44}.rep-card strong{display:block;font-size:1.45rem;color:#28616b}.rep-card p{margin:.3rem 0;font-size:.86rem}.rep-note{border-left:4px solid #28616b;padding:.7rem 1rem;background:#edf5f5;color:#203a43;margin:1rem 0}.rep-limit{border-left:4px solid #b14a54;padding:.7rem 1rem;background:#fbf0f1;color:#51353c;margin:1rem 0}.rep-bar{height:1.25rem;background:#e5ebee;border-radius:5px;overflow:hidden;margin:.3rem 0 .7rem}.rep-bar span{height:100%;display:block;background:#28616b}.rep-bar.a span{background:#b14a54}.rep-media video,.rep-media img{width:100%;height:auto;border-radius:8px}.rep-media{margin:1.2rem 0}.rep-media figcaption{font-size:.85rem;color:#536871}.rep-embed{aspect-ratio:16/9;width:100%}.rep-embed iframe{width:100%;height:100%;border:0;border-radius:8px}.rep-eq{overflow-x:auto;background:#f4f8f9;padding:.5rem .8rem;border-left:3px solid #82a9ad}.rep-links a{display:inline-block;margin:.2rem .35rem .2rem 0;padding:.35rem .65rem;border:1px solid #8aa8af;border-radius:5px;font-size:.85rem;text-decoration:none}.rep-table{overflow-x:auto}@media(max-width:650px){.rep-grid{grid-template-columns:1fr}}
</style>

<div class="rep-hero"><p class="rep-kicker">Proyecto terminal · QCar 1 · IBERO</p><h1>Consistencia y alcance técnico</h1><p>Trazabilidad de versiones, límites del prototipo y plan de verificación para reproducir los resultados.</p></div>

## 1. Propósito de esta revisión

Se distinguen la arquitectura conceptual del proyecto, el cableado y los algoritmos guardados en `QCar1_hardware_deteciones4(6).slx`, los resultados históricos del equipo y la documentación web. Una diferencia entre estos elementos no significa necesariamente un defecto de implementación: puede reflejar una decisión de diseño, una variante de prueba, una anotación antigua o un componente que quedó en desarrollo. El análisis es estático; no se han modificado los algoritmos ni se ha ejecutado el vehículo.

La revisión (5) se conserva como antecedente, mientras que (6) es el archivo de referencia para el cableado descrito en esta documentación. Los resultados físicos del 30/11/2026 no se atribuyen automáticamente a esa revisión exacta sin un manifiesto de la sesión.

## 2. Estado de los subsistemas

| Subsistema | Estado del material inspeccionado | Alcance demostrable |
|---|---|---|
| QCar 1 y mando humano | Integrado; bloque `basicQCarIO1` y selector de modo | Interfaz física y control de órdenes |
| RGB-D y detección ONNX | Ruta activa, servidor y notebook disponibles | Inferencia, postprocesado y matriz de objetos; falta validar binario desplegado |
| Odometría Wheel/gyro | Función y rama disponibles | Estimación de desplazamiento y giro |
| Odometría LiDAR | Script y comunicaciones disponibles | ICP robusto y pose relativa/acumulada |
| EKF v5 | Función activa en rama de estimación | Fusión con clones de pose; no realimentación lateral en esta revisión |
| VICON | SDK y entrada al modelo | Pose externa, mapeo, comparación y control lateral |
| VO RGB-D | Rama comentada/deshabilitada | Desarrollo investigado, sin desempeño validado final |
| Predictores de conducta | Redes integradas en el modelo | Banderas y probabilidades; métricas de notebooks |
| Gestor longitudinal e ISA | Ruta activa hacia el selector | Restricción de tracción, no freno automotriz certificado |
| Asistencia lateral | Ruta activa basada en VICON y mapa | Corrección compartida en pista |
| Voz y alertas | Scripts e interfaz disponibles | Cambio de modo y avisos; alerta lateral anulada |
| Conos | Rama adicional deshabilitada | No se considera una función de la asistencia final |
| Semáforos ESP32 | Cuatro firmwares y panel disponibles | Infraestructura de escenarios, no V2X de seguridad |
| Registro | Host Disk dedicado a semáforos habilitado en (6) | Configuración disponible; no certifica que se generaron logs históricos |

## 3. Hallazgos y acciones de ingeniería

### 3.1 Percepción y comunicación

| ID | Observación | Evidencia y consecuencia | Verificación propuesta |
|---|---|---|---|
| P01 | Resolución RGB-D | Anotación de captura: 1280 × 720; parámetros del SLX (6): 640 × 480, compatibles con dimensiones del servidor. | Verificar tamaño real del frame, intrínsecos y coherencia de proyección. |
| P02 | Clases YOLO | Notebook con IDs 0–8; comentario del servidor espera 11 × 8400. Este último sería compatible con 4 coordenadas y 7 puntuaciones en ese formato; es un comentario, no una inspección del binario. | Inspeccionar `session.get_outputs()`, metadatos y mapa clase→acción. Probar las nueve clases con imágenes etiquetadas. |
| P03 | Distancia RGB-D | `addDepth` usa intrínsecos y regiones interiores de la caja. La calidad depende de correspondencia RGB/profundidad. | Validar con objetos a distancias conocidas y casos fuera de rango. |
| P04 | Frecuencia nominal frente a efectiva | Modelo de paso fijo 1/30 s, cámara solicitada a 30 Hz y servidores asíncronos. | Medir frames nuevos, RTT, latencia captura-actuación y muestras repetidas. |
| P05 | Pérdida visual en curvas | El informe menciona ceda/glorieta fuera del campo visual. | Medir disponibilidad por pasada y evaluar persistencia de clase sin mantener falsos objetos. |

### 3.2 Localización y carril

| ID | Observación | Interpretación | Verificación propuesta |
|---|---|---|---|
| L01 | `adas_carril` recibe x/y/theta_VICON | El Mux4 conecta VICON directamente. No es control lateral únicamente embarcado. | Reportar dependencia externa; si se migra a EKF, validar de nuevo antes de sustituir la fuente. |
| L02 | `theta_wheel` alimenta `yaw_imu_in` | El comentario de `ekf_fusion` instruye esa conexión: utiliza giro integrado con tiempo real y compensación de sesgo. No se clasifica como error de cableado. | Confirmar convenciones, unidades y comportamiento en marcha/reposo. No recablear solo para coincidir con el nombre. |
| L03 | EKF con 40 clones | Estado de seis variables principales más 40 poses clonadas; correcciones ICP relativas entre secuencias. | Medir correspondencias válidas, rechazos y covarianza; probar desfases y pérdidas de escaneos. |
| L04 | Comparación angular | Entrada `theta_lidar` sin fuente visible. | Confirmar Scope y habilitación antes de interpretar curvas angulares. |
| L05 | VO deshabilitada | Bloque atenuado; falta servidor de odometría visual. | Mantener como antecedente hasta contar con datos y código funcional. |
| L06 | Referencia y evaluación | VICON sirve tanto al carril como a su juez de posición. | Usar referencia independiente del estimador que se evalúa y documentar esta dependencia en el análisis de validez. |

### 3.3 Predicción, control e interacción

| ID | Observación | Consecuencia | Acción propuesta |
|---|---|---|---|
| C01 | Dos bloques de semáforos y ramas alternativas | Su presencia no prueba actuación. La ruta de control se identifica siguiendo las señales a `thr_rna` y `throttle_adas`. | Fijar variante activa, parámetros y pesos, y archivar la versión compilada. |
| C02 | MLP relativa inferior a regla base | 0.789 vs 0.860 F1 macro por pasada. | Comparación controlada; evaluar híbrido o modelo alternativo sin seleccionar por test. |
| C03 | Alto: 2 s de control frente a 0.5 s de juez | Criterios distintos; no es contradicción matemática. | Reportar ambos, más el umbral de velocidad y distancia empleados. |
| C04 | Ceda/glorieta | El juez usa velocidad; no existe tráfico mixto en pista. | Evaluar escenarios multiagente antes de afirmar cumplimiento real de prioridad. |
| C05 | ISA | El límite de 50 km/h se representa con 1.00 m/s en el código inspeccionado, no con 1.389 m/s de la conversión directa. | Describir referencia calibrada/capada y verificar regla de escala de cada versión. |
| C06 | Modo 2 reconocido por software | Los selectores `>0.5` no separan modo 1 y 2; no demuestra autonomía superior. | Probar transiciones y documentar estados realmente autorizados. |
| C07 | Alerta de carril | Entrada 3 sustituida por cero. | No afirmar cobertura audible lateral hasta conectar y verificar el estado. |
| C08 | Voz | 7 órdenes contrarias de 62 intentos válidos; 35 sin respuesta entre 100 intentos. | Confirmación de órdenes, timeout y respaldo físico, con registro de cada intento. |
| C09 | Corte de tracción | La salida cero no equivale a una fuerza de frenado específica. | Registrar velocidad y tiempo/distancia de detención reales. |

### 3.4 Datos, resultados e infraestructura

| ID | Hallazgo | Acción de cierre |
|---|---|---|
| D01 | 20 oportunidades de alto en A frente a 16 en B | Registrar las cuatro diferencias y sus motivos; no imputarlas como éxitos. |
| D02 | mAP50 0.991 en presentación/validación frente a 0.985 en test | Identificar split, modelo PT/ONNX y conjunto evaluado; conservar ambos resultados con su procedencia. |
| D03 | F1 0.913 test por pasada y 0.865 CV de señalamientos | No confundir resultados por frame, por pasada y validación cruzada. |
| D04 | Registro general y entrenamiento deshabilitados en (6) | Activar únicamente las ramas requeridas al adquirir datos; verificar escritura y dimensiones. |
| D05 | Archivos de pesos, mapa y audios no incluidos en la biblioteca inspeccionada | Recuperar versiones exactas, nombres esperados y dependencias; no inventar binarios. |
| D06 | Drive externo | No se verificó acceso ni contenido del enlace de CSV. Archivar un manifiesto de archivos. |
| D07 | Panel de semáforos | Los firmware y Flask sí se recibieron; las capturas muestran 0/4 dispositivos en línea, no una prueba física de red. | 
| D08 | Configuración de red | `devices.json` usa 192.168.2.201–204 mientras valores iniciales del app.py son 172.22.61.101–104. Usar IP reales del montaje y mantener credenciales fuera de GitHub. |
| D09 | Generación de audio y VO | No se dispone del generador MP3 ni del servidor VO en el conjunto de recursos actual. | 

## 4. Revisión de las capturas y del modelo guardado

<figure class="rep-media"><a href="{{ '/assets/capturas/05-adas-carril.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/05-adas-carril.png' | relative_url }}" alt="Entrada de pose del controlador lateral"></a><figcaption>La pose VICON constituye la referencia de realimentación de adas_carril en esta captura.</figcaption></figure><figure class="rep-media"><a href="{{ '/assets/capturas/13-ekf-externo.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/13-ekf-externo.png' | relative_url }}" alt="Entradas de kalman pose"></a><figcaption>Las dos entradas angulares reciben theta_wheel; esta conexión está indicada en el código del EKF.</figcaption></figure><figure class="rep-media"><a href="{{ '/assets/capturas/08-asistente-conductor.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/08-asistente-conductor.png' | relative_url }}" alt="Entrada de estado lateral desactivada"></a><figcaption>La constante cero evita transmitir estados laterales en esta configuración.</figcaption></figure>
| Capturas | Observación relevante |
|---|---|
| 01–02 | Adquisición RGB-D y matriz de detección; comprobar resolución guardada, no solo anotación. |
| 03, 15–16 | Volante, adaptador, selección de mandos y actuadores físicos. |
| 04–05 | Predictores, gestor longitudinal, PI y control lateral. |
| 06–07 | Registros separados de semáforos y validación general. |
| 08, 18 | Voz, modo, TCP y estados de alertas. |
| 09–13, 17, 19–20 | IMU, odometrías, envío de pose, comparación y EKF. |
| 14 | Base temporal común, distinta de las tasas de actualización de cada servicio. |

## 5. Dominio operativo y alcance de las afirmaciones

El prototipo se orienta a asistencia de nivel 2, entendida como referencia de diseño del proyecto. SAE J3016 distingue asistencia sostenida de intervenciones puntuales; no se ha acreditado cumplimiento formal ni homologación. No se afirma que el QCar sea un vehículo autónomo vial ni que los resultados de un circuito a escala se transfieran directamente a un automóvil real.

| Dimensión | Condición evaluada | Fuera del alcance demostrado |
|---|---|---|
| Vehículo | Quanser QCar 1 instrumentado | Vehículos de tamaño completo |
| Entorno | Circuito indoor a escala con señales | Calles públicas, lluvia, noche, obras y tráfico real |
| Posición | Infraestructura VICON y estimadores | GNSS real y operación sin seguimiento externo |
| Participantes | Un conductor con guiones de prueba | Población de principiantes y variabilidad humana |
| Decisión | Predicción de riesgo a partir de variables observadas | Lectura directa de intención o garantía de predicción |
| Seguridad | Observación de respuesta en testbed | Certificación SAE/ISO/UN y reducción de siniestros |

## 6. Plan de verificación de cierre

Las pruebas siguientes son propuestas; no se reportan como realizadas. Deben ejecutarse en condiciones controladas y bajo supervisión del equipo.

| Orden | Ensayo | Evidencia de aceptación |
|---:|---|---|
| 1 | Congelar versiones y revisar dependencias | SLX, pesos, mapa, scripts y configuración identificados |
| 2 | Probar datos de cámara y clases | Matriz de 7 × 10 coherente, confianza/distancia y clases documentadas |
| 3 | Validar VICON, Wheel, LiDAR y EKF | Marcos alineados, secuencias asociadas, métricas con CSV |
| 4 | Comprobar control manual, selección de modo y actuadores | Mandos y luces registrados, respuesta física y parada supervisada |
| 5 | Evaluar fallos de enlace y datos inválidos | Comportamiento seguro documentado y recuperación controlada |
| 6 | Validar cada predictor frente a su baseline | Particiones agrupadas, matrices de confusión y anticipación |
| 7 | Ejecutar escenarios A/B/C con logs completos | Conteos, exclusiones, resultados por vuelta y situación |
| 8 | Validar voz y panel ESP32 | Órdenes correctas, timeouts y conexión real con los cuatro dispositivos |
| 9 | Actualizar documentación y publicar | Enlaces funcionales y versión web asociada a código |

## 7. Registro de cambios y responsabilidad técnica

Antes de modificar un algoritmo, conservar la versión anterior y definir la prueba que justificaría la mejora. Registrar fecha, archivo, motivo, impacto en datos/modelos, parámetros y evidencia posterior. Los hallazgos de este capítulo no se deben interpretar como correcciones implementadas.

<div class="rep-note">El proyecto sí muestra integración física de percepción, control, localización, comunicación e interacción. Documentar con precisión lo que se probó y lo que falta fortalece la credibilidad del trabajo y permite reproducirlo.</div>

Véase [Resultados]({{ '/docs/evaluacion.html' | relative_url }}), [Arquitectura]({{ '/docs/arquitectura.html' | relative_url }}) y [Anexos y referencias]({{ '/docs/fuentes.html' | relative_url }}).
