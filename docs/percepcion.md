---
layout: default
title: Percepción por cámara
parent: Documentación
nav_order: 30
---

# De una imagen del QCar a una detección con distancia

El control necesita saber qué señal se aproxima y a qué distancia está. El detector reconoce la clase y delimita el objeto en la imagen RGB. Después, Simulink relaciona cada caja con la profundidad para decidir cuándo intervenir.

## Qué viaja por la red

| Etapa | Formato | Función |
|---|---|---|
| Simulink → PC, TCP 18006 | Flujo de imágenes JPEG de 640 × 480 px | El servidor delimita cada JPEG por sus marcadores y conserva el completo más reciente para reducir la acumulación de fotogramas antiguos. |
| PC → modelo ONNX | Tensor RGB `float32[1,3,640,640]` | OpenCV decodifica a BGR. El preprocesamiento convierte a RGB, estira la imagen a 640 × 640 y divide las intensidades entre 255. |
| PC → Simulink, TCP 18007 | 240 bytes por resultado | Diez registros de seis valores `float32` little-endian. Cada registro contiene clase, confianza, x1, y1, x2, y2. |
| Interior de Simulink | `single[6,10]` y después `single[7,10]` | Cada columna representa un objeto. La función `addDepth` incorpora la distancia en la séptima fila. |

El servidor `servidor_qcar_best2_jpeg.py` toma la clase de mayor puntuación por candidato. Filtra por confianza mínima de 0.40, aplica supresión de cajas superpuestas con umbral IoU de 0.45 y conserva hasta diez detecciones ordenadas por confianza. Las coordenadas regresan al tamaño RGB original. Las filas sobrantes del arreglo en Python se rellenan con ceros. Una confianza de cero identifica la columna vacía en Simulink, incluso cuando el ID cero es una clase válida.

## Cómo se incorpora la profundidad

`addDepth(detections, depth, Kc, Kd)` recibe la imagen de profundidad cruda en metros y las matrices intrínsecas RGB y de profundidad. Recorta los bordes de cada caja y proyecta la región interior entre las dos imágenes. Esto reduce la influencia del fondo alrededor de la señal. El bloque identifica el grupo de distancias más frecuente dentro del intervalo confiable y promedia las muestras próximas a ese grupo.

| Fila 7 | Lectura |
|---|---|
| 0 | Columna sin detección |
| Distancia positiva en el intervalo de medición | Profundidad de la región del objeto, en metros |
| 99 | Predominio de muestras por encima del rango confiable de 4 m |
| −1 | Datos insuficientes para estimar la distancia |

El bloque incluye un respaldo geométrico específico para el cono cuando su caja tiene ancho suficiente. Su salida de diagnóstico `dbg` permite contrastar la región proyectada, la cantidad de píxeles válidos y los percentiles de profundidad.

## Montaje y primera comprobación

1. Colocar el detector ONNX en el equipo de inferencia. El nombre por defecto es `qcar_v2_roundcdmx_best_2.onnx`. El archivo de pesos es un insumo independiente del script.
2. Preparar NumPy, OpenCV y ONNX Runtime con soporte CUDA. La versión entregada detiene el arranque si el proveedor CUDA falta o si la entrada del modelo tiene otro tipo o dimensiones.
3. Ejecutar el servidor desde el directorio que contiene los pesos. El argumento `--model` también acepta una ruta. La opción `--no-display` permite operar sin ventana de imagen.

   ```bash
   python servidor_qcar_best2_jpeg.py --model qcar_v2_roundcdmx_best_2.onnx
   ```

4. Apuntar ambos Stream Client de Simulink a la IP del servidor. Tras el calentamiento, comprobar la conexión JPEG en 18006 y la de retorno en 18007. Durante una detección, verificar primero la confianza y los bordes de la caja, y después la fila 7 con el objeto a una distancia conocida.

Una figura que reúna el fotograma con la caja detectada, la columna correspondiente y el objeto físico explica el paso de píxeles a metros. Para documentar latencia, usar fotogramas o registros de la misma ejecución y distinguir tiempo de inferencia, transporte y período completo del lazo.

<figure><img src="{{ '/assets/figuras/deteccion.jpg' | relative_url }}" alt="Visualización del detector en la pista del QCar"><figcaption>Detección en pista documentada en la lámina 28.</figcaption></figure>
