---
layout: default
title: "Marco teórico"
nav_order: 20
parent: "Reporte"
---

# Marco teórico
<p class="q-kicker">Fundamentos científicos y conexión con el prototipo</p>
El sistema se divide en percepción, localización, predicción, control e interacción. La revisión sigue los cinco ejes de la lámina 11 de la presentación e incorpora fuentes técnicas y las ecuaciones que justifican las decisiones del diseño.

| Eje | Contenido |
|---|---|
| Seguridad vial | Reglamento CDMX, Fotocívicas, riesgo de principiantes |
| Automatización | SAE, ISA, AEB, LKA, control compartido |
| Percepción | YOLOv8, RGB-D, ONNX, mAP/F1 |
| Localización | Wheel, IMU, ICP robusto, odometría visual, EKF, VICON, grafos |
| Predicción e interacción | MLP, variables temporales, Whisper, plataforma a escala |

## 1. Seguridad vial e infracciones
El reglamento establece límites y preferencias de circulación. En el artículo 9 se regulan límites máximos; las reglas de intersección y preferencias se abordan en el artículo 10. Se debe consultar la edición oficial aplicable: [SEMOVI, Reglamento](https://www.semovi.cdmx.gob.mx/secretaria/marco-normativo/reglamento-de-transito-cdmx). Fotocívicas emplea registros tecnológicos para identificar conductas como exceso de velocidad y cruce en rojo ([SEMOVI](https://www.semovi.cdmx.gob.mx/tramites-y-servicios/vehiculos-particulares/fotocivicas/preguntas-frecuentes-sobre-fotocivicas)). En el laboratorio se busca actuar antes de que el evento se consume. Una parada de dos segundos es una regla del prototipo, no una duración universal de la ley.

La falta de práctica dificulta la anticipación de peligros, la distribución de la atención y la valoración de márgenes de seguridad. La evidencia de [NHTSA sobre conductores jóvenes](https://www.nhtsa.gov/book/countermeasures-that-work/young-drivers/understanding-problem) y [European Road Safety Observatory](https://road-safety.transport.ec.europa.eu/european-road-safety-observatory/statistics-and-analysis-archive/young-people/novice-drivers_en) fundamenta la elección del problema, sin afirmar que todos los principiantes tengan la misma conducta.

## 2. Automatización y control compartido
La taxonomía SAE J3016 distingue la autoridad de control y la responsabilidad de supervisión de cada función.
| Nivel | Autoridad del sistema | Supervisión |
|---|---|---|
| 0 | Sin automatización sostenida | Humana |
| 1 | Control lateral o longitudinal sostenido | Humana |
| 2 | Ambos ejes sostenidos | Humana permanente |
| 3 | Tarea dinámica completa en ODD definido | Usuario disponible para retomar |
| 4 | Tarea y respaldo dentro del ODD | Sistema |
| 5 | Tarea y respaldo en todas las condiciones manejables | Sistema |
ODD: dominio de diseño operativo. Las intervenciones puntuales por sí solas no demuestran nivel 2. El proyecto está **orientado a nivel 2**, no certificado. [SAE J3016 (2021)](https://doi.org/10.4271/J3016_202104); [NHTSA](https://www.nhtsa.gov/vehicle-safety/automated-vehicle-safety).

ISA limita o advierte sobre la velocidad; AEB se orienta a mitigar colisiones mediante frenado de emergencia; LKA corrige desviaciones de carril. El prototipo implementa asistencia longitudinal a señalización e ISA y corrección lateral; no se ha verificado una función AEB automotriz completa. ACC, BSM, FCW, RCTA, DMS y APA son referentes de la revisión, no funciones todas implementadas.

En control compartido, la orden final combina la intención humana y la referencia del controlador. Para el giro, `δ_mix = (1 − w)δ_drv + wδ_c`, con w entre 0 y 1. El peso permite transición gradual y conserva autoridad del conductor cuando se aleja de una situación de riesgo. En el eje longitudinal se emplea un límite superior al pedal, no una aceleración autónoma en modo asistido. Véase [Mulder, Abbink y Boer (2012)](https://pubmed.ncbi.nlm.nih.gov/23156623/).

## 3. Percepción mediante redes convolucionales
YOLOv8 es una familia de detectores de una etapa que estima cajas y categorías en una sola inferencia. Una CNN extrae patrones espaciales; capas multiescala permiten detectar objetos de distintos tamaños. La red entrega candidatos y el postprocesado filtra confianza y suprime cajas solapadas (NMS). La intersección sobre unión (IoU) mide el área común dividida por el área de unión. La precisión es TP/(TP+FP), recall es TP/(TP+FN), F1 es su media armónica. AP integra la curva precisión-recall, mAP promedia AP por categoría; mAP50 utiliza IoU 0.50 y mAP50–95 promedia varios umbrales. No equivale a exactitud del predictor de conducta. [Ultralytics YOLOv8](https://docs.ultralytics.com/models/yolov8) y [métricas](https://docs.ultralytics.com/guides/yolo-performance-metrics/).

ONNX representa el grafo computacional independientemente del entorno de entrenamiento. ONNX Runtime permite desplegarlo con CUDA, sujeto a drivers y librerías compatibles. El servidor transforma BGR a RGB, redimensiona a 640 × 640, normaliza a [0,1] y construye NCHW. El RGB-D permite agregar distancia a la caja; la estimación requiere calibración geométrica y tratamiento de profundidad inválida. [ONNX Runtime](https://onnxruntime.ai/docs/execution-providers/CUDA-ExecutionProvider.html).

## 4. Localización y estimación de estado
La pose planar se representa por (x,y,θ). En el marco del proyecto θ=0 apunta hacia +Y, y el giro a la izquierda es positivo. La odometría integra desplazamientos y rotaciones; los errores acumulativos provocan deriva. Con rueda y giroscopio, para un avance ds se aproxima `dx = −ds·sin(θ)` y `dy = ds·cos(θ)`. El modelo bicicleta idealiza el vehículo por una rueda delantera y otra trasera: `θ̇ = v·tan(δ)/L`; supone rodadura sin deslizamiento lateral. [MathWorks: bicycle kinematic model](https://www.mathworks.com/help/robotics/ref/bicyclekinematicmodel.html).

### LiDAR e ICP con pérdida robusta
El LiDAR mide rangos y ángulos. Tras convertirlos a coordenadas cartesianas, el ICP busca correspondencias entre escaneos y estima transformación rígida. Point-to-line minimiza residuos normales `rᵢ = nᵢᵀ(Rpᵢ + t − qᵢ)`. Huber aplica penalización cuadrática para residuos pequeños y lineal para los grandes: `ρ(r)=r²/2` si |r|≤δ y `δ(|r|−δ/2)` en otro caso. Disminuye influencia de outliers sin eliminarlos necesariamente. El script restringe el movimiento según la geometría no holonómica del QCar. [Open3D: robust kernels](https://www.open3d.org/docs/latest/tutorial/t_pipelines/t_robust_kernel.html); [MathWorks matchScans](https://www.mathworks.com/help/nav/ref/matchscans.html). La librería Open3D es referencia conceptual, no dependencia del script.

### Odometría visual RGB-D
El movimiento puede estimarse siguiendo características entre imágenes y usando profundidad para recuperar escala métrica. Requiere textura, iluminación y solapamiento suficientes. La arquitectura SLX incluye una rama `VISUAL ODOMETRY`, pero no se adjuntó el servidor de VO; no se afirma su desempeño final ni que integre el EKF. [MathWorks Visual SLAM RGB-D](https://www.mathworks.com/help/vision/ug/visual-slam-with-an-rgbd-camera.html).

### Filtro de Kalman extendido
En sistemas no lineales se aproxima el modelo alrededor del estado estimado. Predicción: `x⁻=f(x,u)`, `P⁻=FPFᵀ+Q`. Corrección: innovación `y=z−h(x⁻)`, `S=HP⁻Hᵀ+R`, `K=P⁻HᵀS⁻¹`, `x=x⁻+Ky`. La versión guardada usa clones de poses asociados a secuencias LiDAR para comparar el movimiento relativo en el intervalo correcto, rechaza discrepancias y restringe correcciones. No es una simple media de sensores. [MathWorks EKF](https://www.mathworks.com/help/control/ug/extended-and-unscented-kalman-filter-algorithms-for-online-state-estimation.html).

### VICON y mapa de grafos
La captura óptica externa permite seguir un cuerpo rígido y transformar su pose al marco de la pista. VICON sirve para construir el mapa y comparar estimaciones; en el SLX adjunto también alimenta la asistencia lateral, por lo que esa rama depende de infraestructura externa. Un grafo dirigido G=(V,E) representa posiciones discretas y conexiones en sentido de circulación; cada nodo tiene orientación, curvatura y distancia a cruces. Esta estructura conserva bifurcaciones y permite elegir referencia compatible con la maniobra. [Vicon Robotics](https://www.vicon.com/applications/engineering/robotics/).

### Control longitudinal y lateral
El PI usa error de velocidad e, término proporcional Kp·e e integral Ki·ΣeTs para compensar error sostenido. Se limita la integral y el mando para evitar valores inviables. Un derivativo podría amplificar ruido del encoder, por lo que no se utilizó en el diseño. Stanley combina error lateral y orientación con una corrección dependiente de velocidad. La variante añade curvatura anticipada, punto de control adelantado y mezcla con el conductor. [Thrun et al., Stanley (2006)](https://doi.org/10.1002/rob.20147).

## 5. Predicción de conducta e interacción
Una MLP transforma características normalizadas mediante capas densas, ReLU `max(0,z)` y sigmoide final `1/(1+exp(−z))`. Su salida estima riesgo a partir de variables observadas, no lee intenciones humanas. Se usan distancia, tipo de señal, evolución de velocidad y pedal. El etiquetado por pasada y la validación agrupada reducen la fuga de datos entre frames correlacionados. La confirmación temporal disminuye falsas alarmas, a cambio de latencia. Se debe comparar contra reglas simples y medir generalización por conductor y sesión.

Whisper es un modelo de reconocimiento automático de voz que transcribe audio. La API Groq ejecuta la inferencia remota; el script local interpreta comandos mediante reglas, sin que un LLM libre controle directamente el vehículo. La síntesis de voz usa Edge TTS y caché. La dependencia de red, las confusiones activa/desactiva y el tiempo de respuesta motivan un mando físico de respaldo. [Whisper (Radford et al.)](https://arxiv.org/abs/2212.04356), [Groq Speech-to-Text](https://console.groq.com/docs/speech-to-text).

La plataforma a escala ofrece experimentos repetibles con hardware, sensores y actuadores reales, pero la dinámica, adherencia, iluminación, red, campo visual y comportamiento humano no se trasladan automáticamente al automóvil de tamaño completo. La validación debe reportar límites del dominio y no confundirse con homologación.
