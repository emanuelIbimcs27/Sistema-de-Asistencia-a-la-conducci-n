---
layout: default
title: "Datos y entrenamiento"
nav_order: 50
parent: "Documentación"
---

# Datos y entrenamiento
## Dataset de detección
El notebook `Q_car_detection_2026_v2.ipynb` usa YOLOv8s, Roboflow en formato YOLO, entrenamiento con GPU y configuración de 150 épocas máximas. Se ajusta `data.yaml`, se revisa distribución por clase y se separan validación y test. Exporta ONNX y contrasta métricas PT/ONNX. El modelo binario y el ZIP de imágenes no se adjuntaron.
## Dataset de conducta
`exportar_vuelta_csv.m` abre un archivo `.mat` de Host Disk, transpone a una fila por instante y asigna `t`, 70 campos de detecciones, X/Y/THETA, opcionalmente vel/throttle/nueva_det; agrega `frame=round(t/(1/30))`. Admite 74–77 columnas antes de añadir frame. `entrenamiento.m` es un exportador anterior con pose EKF indicada en comentario y sin vel/throttle, por lo que no sustituye el dataset reciente. Verificar fuente real de X/Y/THETA según el Mux de cada registro.

[Carpeta de CSV de entrenamiento (Google Drive)](https://drive.google.com/drive/folders/1qg7O7QODSx36XOUMc21Gq_52xBz2Oq1c)

El enlace es el proporcionado por el equipo; no se verificó su contenido ni su permiso público. Publicar solo datos autorizados, sin claves ni información personal.

## Esquema por fila
| Campo | Descripción |
|---|---|
| t / frame | tiempo y muestra nominal a 30 Hz |
| clase_1 … dist_10 | 10 objetos con 7 atributos cada uno |
| X, Y, THETA | pose del registro |
| vel, throttle | velocidad y pedal (ver origen antes de etiquetar) |
| nueva_det | indicador opcional de detección nueva |
## Reproducibilidad
Conservar CSV originales, identificación de vuelta, etiqueta por pasada, split por grupo, semilla, versión de notebook, pesos y normalización. No dividir frames aleatoriamente de una misma pasada entre entrenamiento y test. Guardar modelo de semáforo como `modelo_semaforos.mat` con W1,b1,W2,b2,W3,b3,mu,sigma.
