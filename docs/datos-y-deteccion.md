---
layout: default
title: Datos y detección visual
parent: Documentación
nav_order: 50
---
# Datos y detección visual

Una imagen de cámara responde a la pregunta «¿qué hay delante del vehículo?». Una pasada registrada responde a otra pregunta, «¿cómo reaccionó el conductor al acercarse?». El proyecto conserva dos conjuntos de datos para resolverlas. Las cifras de estas páginas proceden de las salidas guardadas en los cuadernos del proyecto.

## Del video al detector

El cuaderno `Q_car_detection_2026_v2.ipynb` abre el conjunto de imágenes etiquetadas `qcar_LAM_detection.v10i.yolov8.zip` en formato YOLO, revisa las rutas de `data.yaml` y entrena un YOLOv8s desde pesos preentrenados. Usa 2 388 imágenes de entrenamiento, 681 de validación y 339 de prueba. Entre las de entrenamiento hay 245 fondos sin objetos etiquetados. Las imágenes de fondo ayudan a evaluar qué patrones podrían confundirse con señales.

| ID | Clase | ID | Clase | ID | Clase |
|---:|---|---:|---|---:|---|
| 0 | Amarillo | 3 | Glorieta | 6 | Alto |
| 1 | Cono | 4 | Límite 20 | 7 | Verde |
| 2 | Rojo | 5 | Límite 50 | 8 | Ceda el paso |

El entrenamiento completó 150 épocas, con entrada de 640 × 640, lote de 16 y semilla 0. El aumento de escala expone al detector a señalamientos de tamaños distintos. El volteo horizontal está desactivado para preservar texto y flechas. El cuaderno evalúa los mejores pesos y comprueba nuevamente la detección después de exportar a ONNX.

| Evaluación | Precisión | Exhaustividad | mAP50 | mAP50–95 |
|---|---:|---:|---:|---:|
| Validación, PyTorch | 0.982 | 0.973 | 0.986 | 0.792 |
| Prueba, PyTorch | 0.977 | 0.975 | 0.985 | 0.800 |
| Prueba, ONNX | 0.969 | 0.983 | 0.985 | 0.799 |

mAP50 resume la precisión media por clase con un solapamiento mínimo de 0.50 entre caja predicha y anotada. mAP50–95 promedia varios umbrales hasta 0.95 y penaliza con mayor exigencia la localización imprecisa. En prueba, la glorieta obtuvo el menor mAP50–95 del detector PyTorch (0.744). El conjunto de prueba contiene 443 objetos anotados. Estas métricas describen la detección en imágenes.

![Seis imágenes de prueba con cajas, etiquetas y confianza del detector]({{ '/assets/modelos/deteccion-test.png' | relative_url }})

*Figura 1. Inferencia con best.pt sobre seis imágenes de prueba. Fuente: salida guardada en la celda «Prueba con imágenes de test».*

## Contrato entre el detector y Simulink

El ONNX exportado usa opset 12, recibe un tensor de forma `1 × 3 × 640 × 640` y produce `1 × 13 × 8400`. Por candidato hay cuatro parámetros de caja y nueve puntuaciones de clase. El servidor recibe JPEG en TCP 18006, filtra por confianza ≥ 0.40, aplica supresión de cajas superpuestas con umbral IoU 0.45 y devuelve por TCP 18007 hasta diez detecciones. El mensaje tiene 240 bytes: diez filas de seis `float32` little-endian, en el orden clase, confianza, x1, y1, x2, y2.

El registro de Simulink incorpora una séptima magnitud, distancia en metros, y representa cada objeto como una columna de su matriz 7 × 10. Un cero en la clase puede corresponder a amarillo o a un espacio vacío. La confianza permite distinguirlos. El cuaderno descarga `qcar_v2_roundcdmx_best.onnx` y el script busca `qcar_v2_roundcdmx_best_2.onnx`. Para repetir una prueba hay que apuntar `MODEL_PATH` a la exportación elegida y conservar la tabla de clases que le corresponde. La identidad binaria entre esos dos nombres queda sin verificar.

## De Host Disk a una tabla de entrenamiento

`exportar_vuelta_csv.m` abre el MAT guardado por Host Disk, lee su primera variable y transpone la matriz para obtener un instante por fila. Calcula `frame = round(t/(1/30))` y escribe el CSV con el mismo nombre base, junto al MAT. Ese índice sigue el reloj de Simulink a 30 Hz. Una detección puede permanecer durante varios pasos entre actualizaciones de cámara.

| Filas del MAT original | Señal | Lectura en el CSV |
|---|---|---|
| 1 | Tiempo | `t`, en segundos |
| 2–71 | Diez objetos, siete valores por objeto | `clase_k, conf_k, x1_k, y1_k, x2_k, y2_k, dist_k` |
| 72–74 | Pose | `X, Y, THETA`; la versión del registro determina su procedencia |
| 75–77, según versión | Cinemática y estado del detector | Formato antiguo con bandera opcional; formato nuevo con `vel, throttle` y bandera opcional `nueva_det` |

El exportador acepta 74, 75, 76 o 77 filas antes de añadir el índice de muestra. Los dos predictores necesitan velocidad y acelerador. El script llamado `entrenamiento.m` implementa la versión anterior del **exportador**: admite el formato de 74 o 75 filas y describe la pose como EKF. El exportador más reciente describe la pose como odometría de ruedas. Los nombres de columna son iguales. La conexión al Mux en la versión que grabó la vuelta determina qué pose se registró.

La carpeta compartida contiene nueve CSV de señalamientos y dos de semáforos, además de los dos cuadernos de predicción. Los nombres coinciden con los diccionarios `ARCHIVOS` de ambos cuadernos. Para repetir el procesamiento, descarga cada grupo, conserva los nombres y colócalos en el directorio de trabajo de su cuaderno. El entrenamiento visual usa el ZIP de imágenes con sus anotaciones. [Abrir carpeta del proyecto](https://drive.google.com/drive/folders/1qg7O7QODSx36XOUMc21Gq_52xBz2Oq1c) · [CSV de señalamientos](https://drive.google.com/drive/folders/1a6qe0u-oq6ZPKqLv6s8WnrUqMhycWsNS) · [CSV de semáforos](https://drive.google.com/drive/folders/1L8U3QVrkD9UVZvfJ4zXAgWtdM37fxKv-)

### Correspondencia con la presentación

La lámina 28 resume precisión 0.970, recall 0.987, mAP50 0.991 y 9.2 ms por imagen. La prueba ONNX que quedó guardada en el cuaderno arroja 0.969, 0.983 y 0.985, respectivamente. La evidencia disponible no identifica ambas series como la misma corrida. Al citar una cifra, conviene indicar el modelo, la partición y la fuente.
