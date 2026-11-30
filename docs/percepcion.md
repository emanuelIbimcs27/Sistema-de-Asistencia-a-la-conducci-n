---
layout: default
title: "Percepción por cámara"
nav_order: 30
parent: "Documentación"
---

# Percepción por cámara
## Adquisición de cámara y profundidad
<figure class="q-evidence"><a href="{{ '/assets/capturas/01-rgb-depth.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/01-rgb-depth.png' | relative_url }}" alt="Captura 01 · Adquisición RGB-D"></a><figcaption><strong>Captura 01 · Adquisición RGB-D.</strong> Video3D Initialize y las dos instancias Video3D Capture entregan rgb_frame y depth_frame; new_rgb e intrínsecos se distribuyen mediante etiquetas. Video3D Extrinsics publica ext. La anotación menciona 30 fps y 1280 × 720; el servidor Python está configurado para 640 × 480. Verificar los parámetros efectivos y el redimensionamiento, no asumir que ambos formatos son iguales. Seleccionar para ampliar.</figcaption></figure>

## Flujo de inferencia
RGB-D adquirido en Simulink → JPEG (servidor configurado para 640×480) → TCP 18006 → decodificación → RGB/resize 640×640 → tensor float32 [1,3,640,640] → ONNX Runtime CUDA → filtro de confianza 0.40 y NMS IoU 0.45 → hasta 10 cajas → TCP 18007 → Simulink → ADD DISTANCE.

`servidor_qcar_best2_jpeg.py` reconstruye JPEG a partir de marcadores SOI/EOI, mantiene el cuadro más reciente, utiliza CUDA sin fallback y devuelve diez objetos con seis valores float32. El servidor no obtiene la profundidad directamente. Simulink calcula la distancia mediante intrínsecos RGB y profundidad y produce la matriz 7×10.

## Integración de inferencia y profundidad
<figure class="q-evidence"><a href="{{ '/assets/capturas/02-deteccion-distancia.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/02-deteccion-distancia.png' | relative_url }}" alt="Captura 02 · Detección y distancia"></a><figcaption><strong>Captura 02 · Detección y distancia.</strong> OBJECT DETECTION transforma rgb_frame en inference. ADD DISTANCE recibe inference, depth_frame, intrin_rgb e intrin_depth y produce matrix_detection; los displays inferiores son instrumentos de diagnóstico, no la ruta de control. Seleccionar para ampliar.</figcaption></figure>

| Fila | Variable | Unidad |
|---|---|---|
| 1 | Clase ID | entero representado numéricamente |
| 2 | Confianza | 0–1 |
| 3–6 | x1, y1, x2, y2 | píxeles |
| 7 | Distancia | m |

La clase cero es válida; una columna vacía se reconoce por su confianza. Las distancias inválidas deben filtrarse antes de usar la detección.
## Clases verificadas del notebook
| ID | Clase |
|---:|---|
| 0 | amarillo |
| 1 | cone |
| 2 | rojo |
| 3 | round |
| 4 | speed20 |
| 5 | speed50 |
| 6 | stop |
| 7 | verde |
| 8 | yield |

<div class="q-note"><strong>Verificación pendiente:</strong> el comentario de postprocesado del servidor menciona salida 11×8400 (siete clases), mientras el notebook final enumera nueve clases (cuatro coordenadas + nueve scores = 13). El ONNX binario no fue adjuntado. Confirmar `session.get_outputs()` y el orden de clases antes de ejecutar; el postprocesado toma las columnas 4 en adelante dinámicamente.</div>

<figure><a href="{{ '/assets/adas-v2/detector.jpg' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/detector.jpg' | relative_url }}" alt="Métricas reportadas de detección, lámina 28"></a><figcaption>Métricas reportadas de detección, lámina 28 · Presentación final del proyecto. Seleccionar para ampliar.</figcaption></figure>

## Métricas y versiones
La lámina 28 informa precisión 0.970, recall 0.987, mAP50 0.991 y 9.2 ms por imagen. En las salidas del notebook adjunto, la evaluación test de 339 imágenes/443 instancias arroja mAP50 0.985 tanto PT como ONNX; mAP50–95 0.800 y 0.799, respectivamente. La evaluación ONNX guardada se ejecutó en CPU (~348.9 ms de inferencia por imagen), no equivale a la latencia del servidor CUDA. Identificar el run y el split antes de combinar resultados.
## Evidencia experimental de percepción
<div class="q-media"><video controls playsinline preload="none" poster="{{ '/assets/videos/deteccion-senales.jpg' | relative_url }}" aria-label="Detección de objetos durante el recorrido"><source src="{{ '/assets/videos/deteccion-senales.mp4' | relative_url }}" type="video/mp4">Tu navegador no admite el video HTML5.</video><p><strong>Detección de objetos durante el recorrido</strong> · 26.8 s. La edición presenta la vista frontal y el detalle de la caja, clase y confianza para señales y semáforos. La detección visible no implica por sí sola una intervención correcta. <a href="{{ '/assets/videos/deteccion-senales.mp4' | relative_url }}">Abrir MP4</a></p></div>

El recorrido original se conserva en [Evidencias experimentales]({{ '/docs/evidencias.html' | relative_url }}).
