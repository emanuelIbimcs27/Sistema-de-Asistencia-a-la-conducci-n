---
layout: default
title: "Datos y entrenamiento"
nav_order: 50
parent: "Documentación"
---

<style>
.mod-hero{background:linear-gradient(125deg,#173842,#28616b);color:#fff;padding:1.35rem 1.55rem;border-radius:12px;margin:1rem 0 1.5rem}.mod-hero h1{color:#fff!important;margin:.25rem 0 .5rem}.mod-hero p{color:#e5f1f2;margin:.25rem 0}.mod-eq{overflow-x:auto;border-left:3px solid #82a9ad;background:#f5f9fa;color:#173c44;padding:.55rem .8rem;margin:.9rem 0;border-radius:4px}.arch-note,.arch-warn{padding:.8rem 1rem;border-left:3px solid #82a9ad;background:#eef5f5;margin:1rem 0;color:#173c44}.arch-warn{border-color:#bd8752;background:#fff6e8}.mod-steps{display:grid;gap:.5rem;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));margin:1rem 0}.mod-steps div{border:1px solid #c7dadd;background:#f4f9f9;border-radius:8px;padding:.7rem}.mod-steps strong{display:block;color:#28616b}
</style>
<script>
window.MathJax = window.MathJax || {tex:{inlineMath:[['\\(','\\)']],displayMath:[['\\[','\\]']]},options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']}};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>

<div class="mod-hero"><p class="q-kicker" style="color:#b8e0df">DOCUMENTACIÓN TÉCNICA · QCAR 1</p><h1>Datos y entrenamiento</h1><p>Dataset visual, registros de conducta, exportación, particiones y evaluación de los modelos.</p></div>

## Dos tareas distintas de aprendizaje
La detección reconoce qué objeto aparece en una imagen; los predictores estiman si la reacción del conductor se parece a una pasada que termina en infracción. Los tres notebooks se pueden descargar y revisar. Sus salidas se conservaron; los datos originales y pesos binarios no se incluyeron.

## Entrenamiento de YOLOv8
El notebook `Q_car_detection_2026_v2` importa un ZIP de Roboflow en formato YOLO, reconstruye data.yaml con rutas absolutas, cuenta instancias y fondos, inicializa pesos `yolov8s.pt` y entrena en Colab con GPU. La salida de conteo guardada registra 2388 imágenes train, 681 valid y 339 test (3408 total, no el número aproximado del encabezado del notebook). Las nueve clases y la correspondencia de IDs se documentan en Percepción.

| Configuración | Valor |
|---|---|
| Épocas máximas / paciencia | 150 / 30 |
| Tamaño / lote | 640 / 16 |
| Semilla | 0 |
| HSV tono/saturación/valor | 0.015 / 0.7 / 0.4 |
| Giro / espejo horizontal | 0 / 0 |
| Mosaic / scale | 1.0 / 0.5 |
| Últimas épocas sin mosaic | 10 |

No se usa espejo porque cambiaría el sentido de texto y flechas; el tono se modifica poco para evitar alterar colores de semáforo. La función `model.export(format="onnx", opset=12, imgsz=640)` produce el modelo para despliegue. Se evalúan PT y ONNX sobre test, no sobre datos de entrenamiento.

## Métricas guardadas de detección

<div class="mod-eq">\[P=\frac{TP}{TP+FP},\quad R=\frac{TP}{TP+FN},\quad F_1=\frac{2PR}{P+R}\]</div>

AP resume el área bajo la curva precisión–recall por clase; mAP50 promedia AP a IoU 0.50 y mAP50–95 promedia sobre umbrales 0.50 a 0.95. No es porcentaje de infracciones prevenidas.

| Conjunto / formato | Precisión | Recall | mAP50 | mAP50–95 |
|---|---:|---:|---:|---:|
| Validación PT | 0.982 | 0.973 | 0.986 | 0.792 |
| Test PT | 0.977 | 0.975 | 0.985 | 0.800 |
| Test ONNX | 0.969 | 0.983 | 0.985 | 0.799 |

Los valores son de las celdas ejecutadas del notebook adjunto, no recalculados. Las métricas de ese notebook no certifican qué binario se usó físicamente.
<figure class="q-evidence"><a href="{{ '/assets/modulos/figuras/yolo-entrenamiento.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/modulos/figuras/yolo-entrenamiento.png' | relative_url }}" alt="Curvas del entrenamiento exportadas de la salida del notebook"></a><figcaption>Curvas del entrenamiento exportadas de la salida del notebook · Seleccionar para ampliar.</figcaption></figure>
<figure class="q-evidence"><a href="{{ '/assets/modulos/figuras/yolo-confusiones.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/modulos/figuras/yolo-confusiones.png' | relative_url }}" alt="Matriz de confusión de evaluación guardada en el notebook"></a><figcaption>Matriz de confusión de evaluación guardada en el notebook · Seleccionar para ampliar.</figcaption></figure>

## Adquisición de datos de conducción
El registro de entrenamiento aplana la matriz 7 × 10 por columnas (70 variables) y combina pose, velocidad y acelerador con el tiempo. `exportar_vuelta_csv.m` transpone el registro Host Disk, nombra los campos y agrega `frame=round(t/Ts)` con Ts=1/30. Los formatos tienen 74 a 77 columnas antes de agregar frame, según incluya velocidad, throttle y bandera de detección; comprobar el orden del Mux y versión de pose. El CSV nuevo con tiempo, frame, 70 campos, pose, velocidad y throttle tiene 77 columnas sin la bandera adicional. Un paso de control no garantiza una nueva imagen.

| Campo | Significado |
|---|---|
| t, frame | Tiempo del modelo e índice nominal |
| clase_i, conf_i | Clase y score (i=1…10) |
| x1_i, y1_i, x2_i, y2_i | Caja en píxeles |
| dist_i | Distancia, con códigos especiales |
| X, Y, THETA | Pose según versión del registro |
| vel, throttle | Velocidad y pedal del conductor |
| nueva_det | Opcional, bandera de dato nuevo |

La limpieza filtra reversa, detecciones inválidas y separa pasadas. Las variables temporales se calculan exclusivamente con el historial disponible. Separar por pasada evita que muestras consecutivas de un mismo evento aparezcan simultáneamente en train y test; con pocas vueltas todavía puede haber correlación entre pasadas de la misma vuelta.

## Registro de validación (diferente al de entrenamiento)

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

## Descargas y reproducción
- [Notebook YOLOv8 original]({{ '/assets/modulos/notebooks/deteccion-yolov8.ipynb' | relative_url }})
- [Notebook de predicción de señalamientos]({{ '/assets/modulos/notebooks/predictor-senalamientos.ipynb' | relative_url }})
- [Notebook de predicción de semáforos]({{ '/assets/modulos/notebooks/predictor-semaforos.ipynb' | relative_url }})
- [Carpeta de CSV de entrenamiento aportada por el equipo](https://drive.google.com/drive/folders/1qg7O7QODSx36XOUMc21Gq_52xBz2Oq1c)

La carpeta Drive no fue descargada ni verificada; confirmar permisos y nombres esperados por los notebooks. El registro de validación de semáforos de 18 entradas necesita su propio lector, no el exportador de detecciones aplanadas.

---
[Arquitectura general e inventario del SLX]({{ '/docs/arquitectura.html' | relative_url }}) · [Interfaces y código fuente]({{ '/docs/interfaces.html' | relative_url }})
