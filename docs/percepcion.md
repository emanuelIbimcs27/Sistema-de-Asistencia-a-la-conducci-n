---
layout: default
title: "Percepción por cámara"
nav_order: 30
parent: "Documentación"
---

<style>
.mod-hero{background:linear-gradient(125deg,#173842,#28616b);color:#fff;padding:1.35rem 1.55rem;border-radius:12px;margin:1rem 0 1.5rem}.mod-hero h1{color:#fff!important;margin:.25rem 0 .5rem}.mod-hero p{color:#e5f1f2;margin:.25rem 0}.mod-eq{overflow-x:auto;border-left:3px solid #82a9ad;background:#f5f9fa;color:#173c44;padding:.55rem .8rem;margin:.9rem 0;border-radius:4px}.arch-note,.arch-warn{padding:.8rem 1rem;border-left:3px solid #82a9ad;background:#eef5f5;margin:1rem 0;color:#173c44}.arch-warn{border-color:#bd8752;background:#fff6e8}.mod-steps{display:grid;gap:.5rem;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));margin:1rem 0}.mod-steps div{border:1px solid #c7dadd;background:#f4f9f9;border-radius:8px;padding:.7rem}.mod-steps strong{display:block;color:#28616b}
</style>
<script>
window.MathJax = window.MathJax || {tex:{inlineMath:[['\\(','\\)']],displayMath:[['\\[','\\]']]},options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']}};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>

<div class="mod-hero"><p class="q-kicker" style="color:#b8e0df">DOCUMENTACIÓN TÉCNICA · QCAR 1</p><h1>Percepción por cámara</h1><p>De la cámara RealSense a la matriz de objetos y distancias que consumen los controladores.</p></div>

## Percepción RGB-D

### Captura y detección

Los bloques `Video3D Initialize`, `RGB`, `Depth` y `Video3D Extrinsics` adquieren imagen, profundidad en metros, parámetros intrínsecos y extrínsecos. Aunque la anotación de la captura indica 1280 × 720, los parámetros guardados de ambos bloques RGB y Depth en la versión (6) son **640 × 480**. La frecuencia solicitada es 30 Hz. `OBJECT  DETECTION` comprime el RGB en JPEG y envía los bytes por TCP 18006. El servidor externo realiza inferencia ONNX y devuelve hasta diez objetos por TCP 18007. `Reshape1` reconstruye las seis variables de cada detección.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/01-rgb-depth.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/01-rgb-depth.png' | relative_url }}" alt="Figura 5. Adquisición RGB-D y parámetros de cámara"></a><figcaption>Figura 5. Adquisición RGB-D y parámetros de cámara · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/02-deteccion-distancia.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/02-deteccion-distancia.png' | relative_url }}" alt="Figura 6. Detección visual y cálculo de distancia mediante ADD DISTANCE"></a><figcaption>Figura 6. Detección visual y cálculo de distancia mediante ADD DISTANCE · Seleccionar para ampliar.</figcaption></figure>

### Función addDepth

`addDepth(detections, depth, Kc, Kd)` recibe las detecciones y la imagen de profundidad, proyecta una región interior de cada caja a partir de intrínsecos, excluye bordes y píxeles inválidos y utiliza un histograma de distancias para seleccionar una estimación robusta. Para conos incluye una alternativa geométrica basada en el ancho de la caja. Es una aproximación: la entrada de extrínsecos no está conectada a esta función.

| Fila | Contenido |
|---:|---|
| 1 | ID de clase |
| 2 | Confianza |
| 3–6 | x1, y1, x2, y2 (píxeles) |
| 7 | Distancia (m) |

La matriz es `single` de 7 × 10. En la distancia, 0 corresponde a columna vacía, −1 a dato no disponible y 99 a fuera de rango. El rango confiable configurado es 0.15–4 m. Un ID 0 sí puede representar una clase válida, por lo que debe comprobarse la confianza.

Código: [addDepth (.m)]({{ '/assets/arquitectura/matlab/addDepth.m' | relative_url }}) · [servidor_qcar_best2_jpeg.py]({{ '/assets/arquitectura/python/servidor_qcar_best2_jpeg.py' | relative_url }}).

## Cadena de procesamiento en Python
El servidor conserva el JPEG completo más reciente para evitar acumular fotogramas antiguos. El delimitador de inicio es `FF D8` y el de fin `FF D9`; TCP no entrega necesariamente un JPEG por llamada a `recv`. Se decodifica BGR con OpenCV, se convierte a RGB, se redimensiona directamente a 640 × 640 (sin letterbox), se normaliza y se cambia el orden HWC a NCHW. ONNX Runtime exige CUDAExecutionProvider en esta versión; no habilita fallback silencioso. El calentamiento ejecuta cinco inferencias de entrada cero.

<div class="mod-eq">\[I_{\mathrm{net}}=\operatorname{NCHW}\left(\frac{\operatorname{resize}(I_{RGB},640,640)}{255}\right)\]</div>

| Parámetro de ejecución | Valor del servidor |
|---|---|
| Entrada | 1 × 3 × 640 × 640, float32 |
| RGB de origen | 640 × 480 |
| Confianza mínima | 0.40 |
| IoU de NMS | 0.45 |
| Detecciones máximas | 10 |
| Puertos | 18006 / 18007 |

El postprocesamiento elige el máximo score de clase, transforma centro y dimensiones en esquinas, reescala las cajas al tamaño de imagen y aplica supresión de máximos no deseados (NMS). La intersección sobre unión cuantifica el solapamiento de cajas A y B:

<div class="mod-eq">\[\operatorname{IoU}(A,B)=\frac{|A\cap B|}{|A\cup B|}\]</div>

El resultado hacia Simulink contiene 60 valores float32; no incluye aún distancia. El formato lógico es 10 objetos con seis campos, reconstruidos como 6 × 10 en MATLAB.

## Estimación de profundidad: geometría y robustez
`addDepth` usa el ancho y alto de la caja para seleccionar una zona central: recorta 25 % de cada lado, 30 % arriba y 20 % abajo. Con intrínsecos RGB (c) y depth (d), transforma cada esquina de esa región usando la aproximación de mismo rayo:

<div class="mod-eq">\[u_d=c_{x,d}+\frac{f_{x,d}}{f_{x,c}}(u_c-c_{x,c})+D_U,\qquad v_d=c_{y,d}+\frac{f_{y,d}}{f_{y,c}}(v_c-c_{y,c})+D_V\]</div>

Redondea, convierte los índices a base 1 y recorta al tamaño del frame. DU y DV son cero en la versión guardada. No realiza una transformación estéreo completa con extrínsecos; puede fallar por paralaje y desalineación.

| Filtro | Configuración |
|---|---|
| Profundidad válida | 0.15–4 m |
| Lectura lejana | mayor que 4 y hasta 10 m |
| Mínimo de píxeles válidos | 15 |
| Muestreo máximo | 4096 |
| Ancho del histograma | 0.05 m |
| Diagnóstico | ROI, número de válidos, percentiles 10/50/90 |

Se selecciona la moda suavizada del histograma (bin y vecinos), luego se promedian las profundidades del grupo dominante. Si más de la mitad de lecturas con dato están fuera del rango confiable y hay al menos 15 lejanas, devuelve 99; si faltan suficientes datos, −1. Los conos tienen una alternativa geométrica calibrada mediante el ancho de caja; no constituye una medición general de distancia.

## Identificación de clases
| ID | Clase | Uso en el ADAS |
|---:|---|---|
| 0 | amarillo | Predictor de semáforos |
| 1 | cone | Rama de conos comentada |
| 2 | rojo | Predictor de semáforos |
| 3 | round | Predictor de glorieta |
| 4 | speed20 | ISA |
| 5 | speed50 | ISA |
| 6 | stop | Predictor de alto |
| 7 | verde | Fin de maniobra semáforo |
| 8 | yield | Predictor ceda |

Esta correspondencia proviene de la salida guardada del notebook YOLO. Para nueve clases la cabeza de detección sin objectness separado tiene 4+9=13 canales; un comentario del servidor menciona 11. El código calcula dinámicamente las columnas de scores, pero es necesario comprobar el ONNX real y sus IDs antes de operar. No se adjuntó ese binario.

## Evidencia de funcionamiento
<div class="q-media"><video controls playsinline preload="none" poster="{{ '/assets/videos/deteccion-senales.jpg' | relative_url }}" aria-label="Detección de objetos durante el recorrido"><source src="{{ '/assets/videos/deteccion-senales.mp4' | relative_url }}" type="video/mp4">Tu navegador no admite el video HTML5.</video><p><strong>Detección de objetos durante el recorrido</strong> · 26.8 s. La edición presenta la vista frontal y el detalle de la caja, clase y confianza para señales y semáforos. La detección visible no implica por sí sola una intervención correcta. <a href="{{ '/assets/videos/deteccion-senales.mp4' | relative_url }}">Abrir MP4</a></p></div>

<figure class="q-evidence"><a href="{{ '/assets/modulos/figuras/yolo-prueba.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/modulos/figuras/yolo-prueba.png' | relative_url }}" alt="Ejemplos de inferencia guardados en el notebook de detección"></a><figcaption>Ejemplos de inferencia guardados en el notebook de detección · Seleccionar para ampliar.</figcaption></figure>

Entrenamiento, configuración, métricas y descarga del notebook: [Datos y entrenamiento]({{ '/docs/datos-y-deteccion.html' | relative_url }}).

---
[Arquitectura general e inventario del SLX]({{ '/docs/arquitectura.html' | relative_url }}) · [Interfaces y código fuente]({{ '/docs/interfaces.html' | relative_url }})
