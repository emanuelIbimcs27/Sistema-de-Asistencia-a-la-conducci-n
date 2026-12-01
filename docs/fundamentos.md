---
layout: default
title: "Marco teórico"
nav_order: 20
parent: "Reporte"
---

# Marco teórico
<p class="q-kicker">Investigación aplicada · Fundamentos científicos y decisiones de ingeniería</p>

<style>
.mt-hero{background:linear-gradient(125deg,#193b49,#28616b);border-radius:12px;color:white;padding:1.4rem 1.6rem;margin:1rem 0 1.5rem}.mt-hero p{color:#e1edf0;margin:.4rem 0}.mt-hero strong{color:white}.mt-note{border-left:4px solid #28616b;background:#edf5f5;color:#233843;padding:.8rem 1rem;margin:1rem 0;border-radius:0 6px 6px 0}.mt-limit{border-left-color:#b3283d;background:#f9eff1;color:#50343c}.mt-eq{overflow-x:auto;border:1px solid #dce5e8;border-radius:8px;background:#f5f9fa;color:#193b49;text-align:center;padding:.6rem 1rem;margin:1rem 0}.mt-flow{display:flex;flex-wrap:wrap;gap:8px;margin:1rem 0}.mt-flow span{flex:1 1 125px;text-align:center;padding:.65rem;background:#e8f1f2;border:1px solid #bdd7d9;border-radius:7px;font-weight:600;color:#23505a;font-size:.85rem}.mt-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:1rem 0}.mt-card{background:#f7fafb;border:1px solid #dce5e8;border-top:4px solid #28616b;border-radius:9px;padding:1rem;color:#233843}.mt-card strong{color:#193b49}.mt-card p{margin:.4rem 0;font-size:.88rem}.mt-fig{margin:1.2rem 0}.mt-fig img{max-width:100%;height:auto;border-radius:8px;border:1px solid #dce5e8}.mt-fig figcaption{font-size:.8rem;color:#526671}@media(max-width:650px){.mt-grid{grid-template-columns:1fr}}
</style>
<script>
window.MathJax=window.MathJax||{tex:{inlineMath:[['\\(','\\)']],displayMath:[['\\[','\\]']]},options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']}};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>

<div class="mt-hero"><p><strong>De la seguridad vial a un sistema ciberfísico de asistencia</strong></p><p>La investigación reúne cinco áreas interdependientes: seguridad vial, automatización, percepción, localización y predicción e interacción. Cada una aporta criterios que se transforman en requerimientos, algoritmos y pruebas sobre el Quanser QCar 1.</p></div>

Este capítulo presenta los conocimientos necesarios para fundamentar el desarrollo. Las referencias externas explican principios generales; las configuraciones y resultados del prototipo proceden de sus scripts, notebooks y modelo Simulink. La selección de tecnologías se analiza en términos de función, alternativas, ventajas y restricciones. Los detalles de código y puesta en marcha se encuentran en la sección de Documentación. No se trata de una revisión sistemática exhaustiva: es una revisión técnica dirigida a los problemas de ingeniería del proyecto.

<div class="mt-flow"><span>Normativa y riesgo</span><span>Percepción del entorno</span><span>Estimación de estado</span><span>Predicción de conducta</span><span>Control e interacción</span><span>Validación física</span></div>

## 1. Seguridad vial e infracciones

### 1.1. Seguridad vial como problema de ingeniería

La conducción urbana es una tarea dinámica en la que una persona debe reconocer señales, interpretar reglas, estimar distancias, controlar el movimiento del vehículo y adaptarse a otros usuarios. Un error de percepción o de decisión puede producir un incumplimiento normativo, incluso si no ocurre una colisión. Por tanto, infracción, situación de riesgo y siniestro son conceptos relacionados pero distintos. El proyecto se orienta a la prevención de determinadas infracciones observables en un circuito; no mide directamente la disminución de lesiones ni de accidentes.

La OMS informó en su reporte mundial de 2023 alrededor de 1.19 millones de muertes anuales por tránsito [1]. La velocidad es especialmente relevante porque modifica el tiempo disponible para reaccionar y la energía del impacto. Para un vehículo de masa constante, la energía cinética aumenta con el cuadrado de la velocidad.

<div class="mt-eq">\[E_c=\frac12mv^2,\qquad d_r=vt_r,\qquad d_b\approx\frac{v^2}{2a}.\]</div>

Aquí `a` es la magnitud de una desaceleración constante idealizada, y `t_r` el tiempo previo a la acción. La distancia total idealizada es la suma de reacción y frenado. En un automóvil que circula a 50 km/h, un segundo de reacción representa 13.89 m; a 20 km/h representa 5.56 m. La energía a 50 km/h es 6.25 veces la correspondiente a 20 km/h. Este ejemplo no predice la distancia de detención del QCar: su masa, actuadores, adherencia y escala son diferentes.

La prevención puede abordarse en distintas capas: infraestructura vial, capacitación, vigilancia, diseño de vehículos y asistencia tecnológica. El ADAS actúa en la última capa, pero no reemplaza las demás. Su intervención debe ser oportuna y proporcional, ya que actuar ante un falso riesgo también puede perturbar al conductor.

### 1.2. Reglamento de Tránsito de la Ciudad de México

El reglamento constituye la referencia normativa para transformar comportamientos cotidianos en escenarios verificables. La consulta oficial de la Consejería Jurídica identifica una reforma del 30 de junio de 2026 [2]; para el informe se conserva el sentido de las situaciones seleccionadas y se recomienda consultar la edición aplicable al momento de cada ensayo. El artículo 9 se relaciona con los límites de velocidad y el artículo 10 con reglas de preferencia y circulación en intersecciones. No basta detectar una señal: debe interpretarse su relación con el carril, el sentido de circulación y el estado del vehículo.

| Situación vial | Información necesaria | Traducción al testbed | Límite de la representación |
|---|---|---|---|
| Alto | Señal, aproximación, velocidad y ubicación | Solicitud de detención, tiempo detenido | Los 2 s programados son una regla del prototipo, no una duración legal universal. |
| Ceda el paso | Prioridad, tráfico concurrente y oportunidad de incorporación | Reducción de velocidad ante la señal | No demuestra cesión real sin otro usuario que tenga prioridad. |
| Glorieta | Sentido y preferencia del tránsito dentro de la glorieta | Reducción antes del acceso | No verifica negociación con tráfico mixto. |
| Semáforo | Color, orientación de la señal, línea de alto | Predicción de cruce indebido y corte de tracción | Requiere asociación correcta al carril y referencia de línea. |
| Velocidad | Límite aplicable, velocidad medida | Referencias experimentales de 20 y 50 km/h | Escala y tope experimental, no equivalencia dinámica exacta. |
| Carril | Geometría, posición, orientación y maniobra | Corrección progresiva del giro | Un mapa de laboratorio no sustituye todas las reglas de cambio de carril. |

La selección de estas situaciones se relaciona con la posibilidad de instrumentarlas mediante cámara, profundidad, encoder, mapa y posición externa. No se incluyeron detección de cinturón, alcohol ni teléfono, porque requerirían instrumentación y validación distintas de las disponibles.

### 1.3. Fotocívicas: evidencia para priorizar escenarios

El programa Fotocívicas utiliza registros tecnológicos y un esquema de consecuencias cívicas para determinadas conductas de circulación [3]. No es una medida directa del número de siniestros ni identifica necesariamente conductores únicos o principiantes. En el informe de la SSC de enero a junio de 2025 empleado en el proyecto [4], se registraron 1,811,431 sanciones, de las cuales 1,185,257 correspondieron a exceso de velocidad y 80,295 al incumplimiento de la señal de alto del semáforo. En conjunto representan aproximadamente 69.86 % del total del periodo.

La investigación utiliza estos registros como evidencia de relevancia para priorizar velocidad y semáforos; no como prueba de que la asistencia propuesta reduzca automáticamente las sanciones reales. Para ello se requerirían ensayos adicionales, seguimiento de usuarios y una definición homogénea de oportunidades de infracción. El análisis estadístico y su interpretación se desarrollan en Contexto y problemática.

### 1.4. Factores de riesgo en conductores principiantes

La experiencia permite automatizar tareas operativas y dedicar recursos cognitivos a la observación y anticipación del entorno. Una persona con poca práctica puede concentrarse en mantener la trayectoria, accionar pedales y coordinar el volante, reduciendo la atención disponible para reconocer cambios de prioridad. La investigación sobre conductores jóvenes y percepción de peligros de NHTSA [5] señala la importancia de la anticipación y de la búsqueda visual. Edad y experiencia no son equivalentes: esta evidencia orienta el diseño, pero no describe por igual a todos los principiantes.

| Factor investigado | Consecuencia posible | Requerimiento derivado |
|---|---|---|
| Percepción tardía del peligro | Detectar una señal cuando ya queda poca distancia | Identificación anticipada y estimación de distancia. |
| Atención dividida | Omitir una señal mientras se controla el volante | Alertas breves, contextualizadas y no repetitivas. |
| Valoración incorrecta de velocidad | Mantener tracción excesiva durante aproximación | Medición de velocidad y limitador activo. |
| Falta de anticipación | Iniciar la desaceleración demasiado tarde | Uso de evolución temporal del pedal y velocidad. |
| Correcciones bruscas | Oscilaciones o desviación de carril | Control compartido con intervención gradual. |
| Dependencia excesiva de la asistencia | Pérdida de vigilancia o confianza injustificada | Modo explícito, supervisión y respaldo manual. |

En términos de factores humanos, el diseño debe equilibrar ayuda y autonomía del usuario. Una alerta sin relación temporal con el peligro puede distraer; una corrección excesiva puede entrar en conflicto con una maniobra válida. Por ello se estudian tanto las infracciones evitadas como las intervenciones innecesarias.

<div class="mt-note"><strong>Decisión derivada:</strong> utilizar escenarios de riesgo observables, un conductor humano real, una cadena de detección y predicción y una asistencia que modifica el mando sin asumir que el usuario está fuera del lazo.</div>

## 2. Automatización y sistemas ADAS

### 2.1. Taxonomía SAE J3016 y dominio operativo

ADAS significa Advanced Driver Assistance Systems. Es un término amplio para funciones que informan, advierten o intervienen en tareas de conducción. SAE J3016 clasifica funciones de automatización de acuerdo con quién ejecuta la tarea dinámica de conducción y quién responde cuando se alcanzan los límites de operación. Se conserva la edición de 2021 utilizada durante el proyecto [6]; SAE también identifica una revisión de septiembre de 2026 [7]. El nivel se atribuye a una función activa bajo condiciones determinadas, no necesariamente al vehículo completo.

| Nivel | Descripción | Control lateral y longitudinal | Responsabilidad de supervisión/respaldo |
|---:|---|---|---|
| 0 | Sin automatización sostenida | Conductor; pueden existir alertas o intervenciones puntuales | Conductor |
| 1 | Asistencia | Sistema en un eje de forma sostenida | Conductor |
| 2 | Automatización parcial | Sistema en ambos ejes de forma sostenida | Conductor supervisa y responde |
| 3 | Automatización condicional | Sistema realiza la tarea dinámica dentro del ODD | Usuario disponible para responder a solicitudes de transición |
| 4 | Alta automatización | Sistema realiza tarea y respaldo dentro del ODD | Sistema dentro de su dominio |
| 5 | Automatización completa | Sistema en todas las condiciones manejables por un humano | Sistema |

El dominio de diseño operativo (ODD) describe las condiciones para las cuales una función fue concebida: geometría, velocidad, infraestructura, iluminación y disponibilidad de sensores. En este proyecto se restringe a una pista a escala, señalización conocida, rango acotado de velocidad, red local y seguimiento VICON disponible para la corrección lateral. Una función de emergencia puntual no se convierte en nivel 2 solo por modificar el acelerador y el giro. El prototipo está **orientado a SAE nivel 2**; no se afirma homologación o cumplimiento integral del estándar.

### 2.2. Estudio comparativo de tecnologías

La revisión de tecnologías de asistencia de NHTSA [8] y de requisitos europeos de ISA [9] ayuda a separar objetivos que suelen confundirse. Las funciones comerciales se utilizan como referentes de diseño, no como afirmación de que el prototipo las reproduce por completo.

| Tecnología | Principio | Información requerida | Relación con el proyecto |
|---|---|---|---|
| ISA | Asistencia al cumplimiento de la velocidad | Límite válido y velocidad propia | Limitador PI con señales 20/50. |
| AEB | Intervención ante riesgo de colisión inminente | Obstáculo, velocidad relativa y riesgo | Referente; el corte de tracción ante señal no constituye AEB validado. |
| FCW | Advertencia de colisión frontal | Distancia y aproximación a un objeto | Referente de advertencia anticipada; no se valida colisión frontal. |
| ACC | Ajuste de velocidad y separación respecto al vehículo precedente | Velocidad y distancia relativas | Referente longitudinal; no se controla seguimiento vehicular. |
| LDW | Advertencia de salida de carril | Posición respecto a límites | Fundamento de estados de invasión. |
| LKA | Corrección para evitar abandono involuntario | Referencia lateral, orientación | Stanley modificado con mapa de grafos. |
| LCC | Centrado de carril sostenido | Trayectoria y geometría | Referente de seguimiento, distinto de asistencia que conserva el giro humano. |
| BSM/RCTA | Vigilancia lateral o tráfico cruzado trasero | Sensores de objetos en regiones pertinentes | Investigados; fuera del alcance validado. |
| DMS | Monitoreo del conductor | Cámara interior u otras señales | No implementado; el predictor observa comportamiento del mando. |
| APA | Asistencia al estacionamiento | Obstáculos, geometría y maniobra | Fuera del alcance. |

### 2.3. Asistencia inteligente de velocidad (ISA)

ISA relaciona un límite de velocidad aplicable con la velocidad actual. Una arquitectura típica incluye reconocimiento de señal o información cartográfica, selección del límite, comparación y retroalimentación al conductor. Puede ofrecer advertencias o influir en el mando longitudinal. La normativa europea se estudia como referencia técnica, no como disposición aplicable en México ni certificación del QCar.

En la implementación se selecciona la señal mediante clase, confianza y persistencia. La clase detectada se mantiene como límite hasta que se confirma otra y se cumple la lógica de cambio. Los límites restrictivos se aplican anticipadamente; el aumento de límite considera distancia restante estimada. Con el factor lineal de escala 10, la referencia nominal se calcula así:

<div class="mt-eq">\[v_{\mathrm{esc}}=\frac{V_{\mathrm{km/h}}}{3.6\cdot10}.\]</div>

20 km/h corresponde a 0.5556 m/s. Para 50 km/h corresponderían 1.3889 m/s, pero el modelo final utiliza 1.00 m/s; sin límite confirmado, 1.30 m/s. Es una elección de seguridad experimental y no una reproducción exacta de la dinámica a escala.

El PI calcula una cota del mando positivo. Para asistencia activa y error positivo:

<div class="mt-eq">\[e_k=v_{\mathrm{lim}}-m-|v_k|,\qquad I_k=\operatorname{sat}_{[0,I_{\max}]}(I_{k-1}+T_se_k),\]</div>
<div class="mt-eq">\[u_{\mathrm{cap}}=\operatorname{sat}_{[0,u_{\max}]}(K_pe_k+K_iI_k),\qquad u_{\mathrm{out}}=\min(u_{\mathrm{in}},u_{\mathrm{cap}}).\]</div>

| Parámetro implementado | Valor |
|---|---:|
| Periodo nominal | 1/30 s |
| Kp / Ki | 0.45 / 0.12 |
| Margen | 0.035 m/s |
| Límite de integral | 1.0 |
| Techo de tracción | 0.20 |

Al alcanzar el umbral se corta la tracción positiva y se reinicia la integral. No es control crucero, ya que no aumenta por sí solo la petición del conductor. La selección de PI evita diferenciar la señal de velocidad ruidosa y es una decisión razonada, no una comparación empírica de PI y PID. La detención real depende de la inercia y del vehículo. Véase [control longitudinal y lateral]({{ '/docs/control.html' | relative_url }}).

### 2.4. AEB y el problema de anticipar una detención

Una función AEB suele estimar una situación de colisión y activar freno cuando las condiciones lo requieren. Un indicador conceptual es el tiempo hasta colisión para distancia positiva y velocidad de cierre positiva:

<div class="mt-eq">\[TTC=\frac{d}{v_{\mathrm{cierre}}}.\]</div>

El TTC tiene limitaciones: supone velocidades aproximadamente constantes, no describe por sí solo la intención del conductor y requiere saber qué objeto constituye un riesgo. Ante una señal de alto, el objetivo es respetar una línea o punto de detención; no necesariamente evitar una colisión con el poste. En el proyecto se investigó AEB para entender la intervención longitudinal, pero se implementó una lógica de predicción de incumplimiento y gestión de tracción. El sistema genera luz de paro y reduce o corta aceleración; no se ha demostrado un actuador de freno independiente ni cumplimiento de requisitos AEB comerciales.

### 2.5. Asistencia de carril y geometría de control

La asistencia lateral requiere estimar dónde está el vehículo con respecto al carril y su orientación. Una estrategia de visión directa puede detectar marcas viales, pero pierde robustez con bifurcaciones, sombras y marcas discontinuas. Un mapa de referencia permite definir la geometría aun donde no existe una línea visible continua; exige a cambio una pose confiable y correspondencia correcta del carril.

Stanley es un referente de seguimiento de trayectoria [10]. La ley modificada del prototipo combina compensación anticipativa de curvatura, error angular y lateral. Con la convención del proyecto:

<div class="mt-eq">\[\delta_c=\arctan(L\kappa)-K_\psi e_\psi-\arctan\!\left(\frac{K_{lat}e_{lat}}{v+v_0}\right).\]</div>

`L` es la distancia entre ejes, `κ` la curvatura del nodo, `eψ` el error de orientación y `elat` el desplazamiento transversal. `v0` regulariza la división a baja velocidad. En el código `L=0.256 m`, `Klat=1.5`, `Kψ=1.0`, `v0=0.30 m/s`; se utiliza un punto de control 0.15 m adelantado. La dirección se satura a ±0.5 rad. Las ganancias tienen sentido bajo las unidades y convención de ese modelo, no son parámetros universales para automóviles.

### 2.6. Human-in-the-loop y control compartido

En un sistema human-in-the-loop el conductor permanece en el ciclo de percepción, decisión y actuación. El trabajo de Mulder, Abbink y Boer [11] es un referente de asistencia compartida mediante interacción háptica. En el prototipo se utiliza mezcla de órdenes de software, no se afirma implementación de realimentación háptica activa en el volante.

<div class="mt-eq">\[\delta_{\mathrm{mix}}=(1-w)\delta_d+w\delta_c,\qquad 0\le w\le1.\]</div>

La separación geométrica nominal al borde, con carril de 0.36 m y coche de 0.21 m, es 0.075 m. La zona libre del algoritmo es 0.03 m lejos de intersecciones. La asistencia crece al aproximarse al borde y amplía tolerancias en cruces. El peso se limita en su variación por muestra; el mando correctivo no debe debilitar una corrección humana que ya actúa en el sentido adecuado. La implementación final utiliza VICON como pose de entrada de `adas_carril`, no el EKF. El selector de modo emplea `modo_final > 0.5` para elegir órdenes ADAS en lugar de manuales.

<div class="mt-note"><strong>Decisión de ingeniería:</strong> separar predicción de control; limitar la tracción sin imponer aceleración y corregir el giro con una asistencia progresiva. Validar el control manual, el control asistido y la intervención cuando el conductor respeta las reglas.</div>

## 3. Percepción

### 3.1. El problema de reconocer el entorno

La percepción transforma medidas de sensores en información interpretable por el sistema de decisión. En este proyecto debe determinar qué señal existe, dónde aparece en la imagen, con qué confianza se reconoce y aproximadamente a qué distancia se encuentra. Clasificación, detección y segmentación son tareas diferentes: la primera asigna una etiqueta a una imagen; la segunda localiza instancias mediante cajas; la tercera asigna etiquetas a píxeles. La detección resulta adecuada para varias señales simultáneas y para asociar sus cajas con profundidad.

| Alternativa | Ventajas | Restricciones |
|---|---|---|
| Umbral de color y contorno | Costo computacional bajo, fácil interpretación | Sensible a iluminación, perspectiva y objetos parecidos. |
| Detector de dos etapas | Refinamiento de regiones candidatas | Mayor complejidad de despliegue y posible costo temporal. |
| YOLO de una etapa | Predicción conjunta y ejecución eficiente | Requiere datos etiquetados y calibración de confianza. |
| Segmentación semántica | Límites detallados por píxel | Etiquetado y cálculo adicionales; no es necesario para cada señal. |

La elección de YOLOv8 se fundamenta en la necesidad de reconocer múltiples objetos por imagen y desplegar el modelo en un servicio separado; no implica que sea superior a todos los detectores para cualquier conjunto de datos.

### 3.2. Redes neuronales convolucionales y YOLOv8

Una CNN aprende filtros espaciales que responden a patrones visuales. Una convolución discreta puede expresarse como:

<div class="mt-eq">\[Y_{i,j,k}=b_k+\sum_{c=1}^{C}\sum_{a=0}^{K_h-1}\sum_{b=0}^{K_w-1}W_{a,b,c,k}X_{i+a,j+b,c}.\]</div>

Los filtros de primeras capas extraen bordes y texturas, mientras las representaciones profundas combinan patrones de mayor complejidad. YOLOv8 utiliza extracción de características, integración multiescala y cabezas de predicción separadas para clase y caja sin anclas predefinidas [12]. La representación multiescala es relevante en la pista porque la señal aparece pequeña a distancia y grande al acercarse.

<div class="mt-flow"><span>Imagen RGB</span><span>Backbone: características</span><span>Neck: escalas múltiples</span><span>Head: clase y caja</span><span>Confianza y NMS</span></div>

El entrenamiento supervisado requiere imágenes con cajas y clases anotadas. El modelo ajusta sus pesos minimizando pérdidas de clasificación y localización; la pérdida de regresión de cajas incluye términos basados en solapamiento y distribución de distancias. No se confunde la optimización del detector con la red neuronal que predice infracciones: resuelven problemas distintos.

### 3.3. Preparación de datos y entrenamiento del detector

El equipo empleó Roboflow y Google Colab para organizar el dataset y entrenar YOLOv8. El notebook entregado reporta 3,408 imágenes: 2,388 de entrenamiento, 681 de validación y 339 de prueba. Las clases son amarillo, cono, rojo, glorieta, velocidad 20, velocidad 50, alto, verde y ceda. La diversidad de ángulos, iluminación, tamaño y fondos es relevante para el desempeño fuera de una imagen particular.

| Configuración del notebook | Valor |
|---|---|
| Tamaño de entrada | 640 píxeles |
| Épocas máximas y paciencia | 150 / 30 |
| Lote y semilla | 16 / 0 |
| HSV | 0.015 / 0.7 / 0.4 |
| Mosaic / escala | 1.0 / 0.5 |
| Giro y espejo horizontal | 0 / 0 |

No reflejar horizontalmente señales con texto o dirección evita crear ejemplos físicamente incoherentes. Las particiones se usan para aprender, seleccionar y evaluar, respectivamente; para generalización a condiciones nuevas conviene separar también sesiones de captura y evitar imágenes casi idénticas entre conjuntos.

### 3.4. Postprocesado y métricas de desempeño

Dos cajas pueden representar la misma instancia. IoU mide cuánto se superponen:

<div class="mt-eq">\[IoU(A,B)=\frac{|A\cap B|}{|A\cup B|}.\]</div>

NMS ordena candidatos por confianza y elimina cajas redundantes según solapamiento. El umbral de confianza determina qué candidatos se consideran; elevarlo puede reducir falsos positivos a costa de omisiones. Para evaluar detección se emparejan cajas predichas con anotaciones de la clase correcta bajo un umbral IoU.

<div class="mt-eq">\[P=\frac{TP}{TP+FP},\quad R=\frac{TP}{TP+FN},\quad F_1=\frac{2PR}{P+R}.\]</div>
<div class="mt-eq">\[AP_c=\int_0^1 P_c(R)\,dR,\qquad mAP=\frac{1}{C}\sum_{c=1}^C AP_c.\]</div>

La expresión integral representa el área bajo la curva precisión-recall; en software se aproxima con interpolación. mAP50 utiliza IoU 0.50; mAP50–95 promedia umbrales entre 0.50 y 0.95 [13]. Una precisión alta no demuestra capacidad de anticipar la infracción; un detector puede reconocer una señal demasiado tarde. La latencia y la primera distancia de detección deben medirse adicionalmente.

| Resultados guardados en el notebook | Precisión | Recall | mAP50 | mAP50–95 |
|---|---:|---:|---:|---:|
| Test PT | 0.977 | 0.975 | 0.985 | 0.800 |
| Test ONNX | 0.969 | 0.983 | 0.985 | 0.799 |

Estas son métricas de archivos de entrenamiento, no una nueva ejecución ni una garantía del modelo binario desplegado. Debe verificarse el nombre, la salida y el orden de clases del ONNX final: el comentario del servidor menciona una forma de salida para siete clases, mientras el notebook reporta nueve. La tabla de clases y la correspondencia con Simulink se detallan en Percepción por cámara.

### 3.5. ONNX, GPU y arquitectura de comunicación

ONNX es una representación interoperable de grafos computacionales [14]. Separa el artefacto entrenado del motor que realiza inferencia. ONNX Runtime ejecuta las operaciones del grafo mediante proveedores de ejecución, entre ellos CUDA [15]. La aceleración depende de compatibilidad entre hardware, controlador, CUDA, cuDNN y versión del runtime.

El QCar dispone de cómputo embarcado Jetson TX2, pero el servidor del proyecto se ejecuta en una PC de procesamiento externa configurada para CUDA. Simulink obtiene imágenes RGB de 640 × 480, las comprime JPEG y transmite al puerto 18006. El servicio selecciona el JPEG completo más reciente, convierte BGR a RGB, redimensiona a 640 × 640, transforma a `float32` y normaliza:

<div class="mt-eq">\[X_{\mathrm{net}}=\frac{X_{\mathrm{RGB}}}{255},\qquad X_{\mathrm{net}}\in\mathbb R^{1\times3\times640\times640}.\]</div>

Este código redimensiona estirando la imagen, no conserva aspecto mediante letterbox. Las coordenadas deben transformarse nuevamente al tamaño original. Se aplican confianza mínima 0.40 y NMS con IoU 0.45, se conservan hasta diez detecciones y se transmiten 60 valores float32 por el puerto 18007. La inferencia no envía por sí sola las distancias: el bloque MATLAB agrega la séptima fila a cada objeto.

La compresión reduce el volumen de transmisión, aunque introduce costo de codificación y posibles artefactos. Un bucle nominal a 30 Hz no significa que la visión produzca 30 imágenes nuevas por segundo. La latencia total incluye captura, codificación, red, inferencia, postprocesamiento, retorno y ejecución del control. Un RTT de comunicación y la latencia extremo a extremo son magnitudes distintas.

### 3.6. RGB-D y estimación de distancia

Una cámara RGB-D combina color y profundidad. En el modelo pinhole, con intrínsecos `fx`, `fy`, `cx`, `cy` y profundidad `Z`, la retroproyección ideal es:

<div class="mt-eq">\[X=(u-c_x)Z/f_x,\qquad Y=(v-c_y)Z/f_y.\]</div>

La correspondencia exacta entre cámaras distintas requiere intrínsecos, distorsión y transformación extrínseca. La arquitectura del QCar adquiere esos parámetros, pero `addDepth` en su versión guardada aproxima la región RGB a profundidad mediante intrínsecos; no aplica una reconstrucción extrínseca 3D completa. Se elige una región interior de la caja y se descartan valores inválidos, usando un histograma para estimar una agrupación de distancias. El intervalo válido del bloque es 0.15–4 m, con mínimo de 15 píxeles y bins de 0.05 m. Objetos del fondo o reflexión pueden contaminar el resultado.

| Fila de `matrix_detection` | Significado |
|---:|---|
| 1 | ID de clase |
| 2 | Confianza |
| 3–6 | Coordenadas x1, y1, x2, y2 |
| 7 | Distancia estimada |

La matriz 7 × 10 es el contrato común entre percepción y predicción. La confianza permite distinguir una detección válida de una columna vacía, porque la clase 0 también representa un objeto real (amarillo). La distancia puede contener códigos especiales de datos ausentes o fuera de alcance. Un algoritmo posterior debe validarla antes de utilizarla.

<div class="mt-note"><strong>Aplicación:</strong> RealSense D435, YOLOv8, Roboflow, Colab, OpenCV, ONNX Runtime, CUDA, TCP/IP y MATLAB Function addDepth convierten datos visuales en variables utilizables por los controladores.</div>

## 4. Localización

### 4.1. Pose, marcos de referencia y modelo cinemático

La localización determina la pose del vehículo respecto a un marco. En el plano:

<div class="mt-eq">\[\mathbf p=[x,y,\theta]^T.\]</div>

Se distingue pose absoluta respecto a la pista y movimiento relativo respecto a una pose anterior. En el proyecto, `θ=0` hacia +Y y el giro positivo corresponde a la izquierda. Las mediciones deben compartir unidades, origen y convención antes de compararse. El modelo bicicleta idealiza un vehículo de dirección delantera con dos ruedas equivalentes:

<div class="mt-eq">\[\dot x=-v\sin\theta,\qquad\dot y=v\cos\theta,\qquad\dot\theta=\frac{v}{L}\tan\delta.\]</div>

Es válido como aproximación cinemática de rodadura sin deslizamiento lateral. El QCar no es holonómico: no puede trasladarse lateralmente de forma independiente en condiciones ideales. La odometría integra el movimiento a partir de sensores; los sesgos y errores de integración se acumulan y producen deriva.

### 4.2. Odometría por ruedas e IMU

El encoder cuenta pulsos asociados a la rotación. La conversión a distancia incorpora resolución, relación de transmisión y radio de rueda. En la implementación:

<div class="mt-eq">\[\Delta s=\frac{\Delta N}{720\cdot4}\frac{13\cdot19}{70\cdot37}2\pi r,\qquad r=0.033\,\mathrm m.\]</div>

La velocidad media de una muestra se obtiene dividiendo el incremento de distancia entre el tiempo transcurrido. El giro se obtiene del giroscopio corregido y no solamente de una relación ideal del ángulo de dirección:

<div class="mt-eq">\[\Delta\theta=(\omega_z-b_g)\Delta t,\qquad\theta_m=\theta_{k-1}+\Delta\theta/2,\]</div>
<div class="mt-eq">\[x_k=x_{k-1}-\Delta s\sin\theta_m,\quad y_k=y_{k-1}+\Delta s\cos\theta_m,\quad\theta_k=\theta_{k-1}+\Delta\theta.\]</div>

La integración por punto medio mejora la aproximación cuando el rumbo cambia durante el paso. La odometría por encoder tiene buena respuesta incremental, pero un radio mal calibrado, ruedas que patinan o una cuenta incorrecta generan errores persistentes. El giroscopio mide velocidad angular; integrar un sesgo constante produce error angular creciente con el tiempo. La corrección en reposo ayuda a reducirlo. La IMU también dispone de acelerómetro y magnetómetro; no se presupone que todas sus señales entren en el EKF final.

### 4.3. Odometría LiDAR: ICP point-to-line

Un LiDAR 2D mide distancias y ángulos en un plano. Con rango `r` y ángulo `φ` expresados en un marco compatible:

<div class="mt-eq">\[\mathbf p_i=[r_i\cos\phi_i,\;r_i\sin\phi_i]^T.\]</div>

La orientación física del sensor debe calibrarse. La función Python convierte ángulos a la convención del QCar, filtra rangos y calidad, y reduce puntos repetidos mediante voxelización. ICP (Iterative Closest Point) estima una transformación entre escaneos por correspondencias y optimización repetida. En una variante point-to-point se minimizan distancias euclidianas; point-to-line [16] utiliza la distancia normal a una superficie local, apropiada para paredes y bordes lineales.

<div class="mt-eq">\[\mathbf T(\mathbf p_i)=R(\alpha)\mathbf p_i+\mathbf t,\qquad r_i=\mathbf n_i^T(R\mathbf p_i+\mathbf t-\mathbf q_i).\]</div>

El árbol `cKDTree` permite buscar vecinos próximos. Una estimación de normales mediante PCA local aproxima la dirección perpendicular a los segmentos de referencia. Se eliminan correspondencias demasiado lejanas o no confiables. El algoritmo itera estimación de correspondencias, linealización y actualización. El modelo no holonómico restringe el movimiento admisible y reduce grados de libertad, a costa de representar peor deslizamientos reales.

### 4.4. Robustez mediante Huber Loss

Una correspondencia incorrecta o un objeto móvil puede producir un residual grande. Mínimos cuadrados lo penaliza cuadráticamente y puede desplazar la solución. La pérdida Huber conserva comportamiento cuadrático cerca de cero y lineal para valores grandes:

<div class="mt-eq">\[\rho_\delta(r)=\begin{cases}\frac12r^2,&|r|\le\delta,\\\delta(|r|-\delta/2),&|r|>\delta.\end{cases}\]</div>
<div class="mt-eq">\[\hat{\boldsymbol\xi}=\arg\min_{\boldsymbol\xi}\sum_i\rho_\delta(r_i(\boldsymbol\xi)),\qquad w_i=\min(1,\delta/|r_i|)\quad(r_i\ne0).\]</div>

El caso `r=0` recibe peso 1. La ponderación reduce la influencia de outliers, no garantiza eliminarlos. En una escena con paredes repetitivas o pocas características, ICP puede quedar mal condicionado o converger a una solución incorrecta. Los umbrales del prototipo regulan estas situaciones.

| Configuración de lidar_odometry.py | Valor |
|---|---:|
| Máximo de iteraciones | 22 |
| Distancia máxima de correspondencia | 0.30 m |
| Umbral Huber | 0.065 m |
| Pares mínimos antes de filtrar | 45 |
| Fracción mínima de correspondencias | 0.25 |
| Escaneos perdidos antes de reanclar | 8 |

Los escaneos se envían en paquetes LICP de 4,332 bytes al puerto 18020. El proceso devuelve una pose acumulada al comparador (18000) y un incremento relativo con identificadores de secuencia al EKF (18021). La odometría LiDAR no usa VICON ni wheel en su estimación propia.

### 4.5. Odometría visual RGB-D

La odometría visual estima el movimiento de la cámara mediante correspondencias temporales. Con profundidad se recupera una escala métrica de puntos 3D. Un procedimiento típico consiste en detectar características (por ejemplo ORB), describirlas, encontrar correspondencias, eliminar asociaciones incorrectas mediante RANSAC y estimar movimiento rígido o pose por reproyección. En un esquema 3D–2D se busca:

<div class="mt-eq">\[\min_{R,\mathbf t}\sum_i\|\mathbf u_i'-\pi(K(R\mathbf P_i+\mathbf t))\|^2.\]</div>

Aquí `π` proyecta una coordenada homogénea al plano de imagen. La estimación puede deteriorarse con iluminación variable, desenfoque por movimiento, baja textura, oclusión y profundidad incompleta. VO calcula desplazamientos sucesivos; SLAM además mantiene un mapa y puede corregir deriva mediante reconocimiento de lugares [17]. La investigación de RGB-D permitió estudiar una alternativa de localización usando la cámara disponible, pero la rama `VISUAL ODOMETRY` aparece comentada en el SLX final, y no se dispone del servidor VO. Por tanto, no se presenta como fuente activa de fusión o resultado experimental final.

| Modalidad | Ventaja | Debilidad | Estado en prototipo |
|---|---|---|---|
| Encoder + gyro | Frecuencia alta, costo bajo | Deriva por sesgo y deslizamiento | Activa |
| LiDAR ICP | Geometría externa, no depende de textura RGB | Escena degenerada, asociación incorrecta | Activa |
| Visual RGB-D | Escala métrica y riqueza visual | Iluminación, textura, costo | Investigada; rama deshabilitada |
| VICON | Referencia externa de pose | Infraestructura, oclusiones | Activa para mapa, evaluación y carril |

### 4.6. Fusión sensorial mediante EKF

Los sensores proporcionan observaciones complementarias; no tienen la misma frecuencia, incertidumbre ni tipo de error. Un filtro de Kalman extendido estima un estado no lineal aproximando localmente modelos mediante jacobianos [18]. Su predicción propaga pose y covarianza:

<div class="mt-eq">\[\hat x_k^-=f(\hat x_{k-1},u_k),\qquad P_k^-=F_kP_{k-1}F_k^T+Q_k.\]</div>

La corrección utiliza una medición `z`, el modelo de observación `h`, la innovación y su covarianza:

<div class="mt-eq">\[\nu_k=z_k-h(\hat x_k^-),\quad S_k=H_kP_k^-H_k^T+R_k,\quad K_k=P_k^-H_k^TS_k^{-1}.\]</div>
<div class="mt-eq">\[\hat x_k=\hat x_k^-+K_k\nu_k,\quad P_k=(I-K_kH_k)P_k^-(I-K_kH_k)^T+K_kR_kK_k^T.\]</div>

La última ecuación muestra la forma de Joseph como formulación robusta general. `Q` expresa incertidumbre del proceso y `R` de la medición; no son pesos fijos de una media aritmética. Un gate de innovación puede rechazar discrepancias mediante la distancia de Mahalanobis:

<div class="mt-eq">\[D^2=\nu^TS^{-1}\nu.\]</div>

El EKF del SLX contiene seis estados principales (x, y, theta, escala gyro, sesgo gyro, escala de avance) y espacio para 40 clones de pose, 126 componentes en total. Los clones permiten asociar una medición relativa del ICP con las poses de sus instantes ancla y actual, evitando comparar desplazamientos que pertenecen a intervalos diferentes. La corrección implementada está restringida principalmente a posición; la existencia de estados adicionales no significa que todos se estimen activamente mediante todas las observaciones.

| Parámetro del EKF guardado | Valor |
|---|---:|
| Clones de pose | 40 |
| Ruido base ICP posición | 0.08 m |
| Término proporcional ICP posición | 0.03 m/m |
| Ruido ICP angular | 0.10 rad |
| Gate ICP | 16.27 |

La entrada denominada `yaw_imu_in` está conectada a `theta_wheel` deliberadamente según el comentario del propio código: se aprovecha la integración del giroscopio con tiempo medido y compensación de sesgo. No se fusiona una orientación independiente dos veces como si fueran sensores no correlacionados. VICON no es una observación del EKF. Su uso en el control lateral sí es directo. Estas diferencias importan al presentar los resultados de autonomía de localización.

### 4.7. VICON como referencia externa

VICON es un sistema de captura de movimiento óptico que estima la posición y orientación de cuerpos rastreados mediante cámaras y marcadores [19]. Para utilizarlo se requiere calibrar el volumen, establecer un origen y definir el cuerpo rígido; el SDK entrega sus transformaciones. El script `vicon.py` se conecta a `localhost:801`, valida Subject y Segment `Qcar2`, ignora mediciones ocluidas, convierte mm a m y calibra la orientación a la convención +Y. El nombre del objeto rastreado no cambia que el prototipo se documente como QCar 1.

Se utiliza VICON para tres propósitos: crear el mapa de carriles, comparar estimaciones de movimiento y entregar pose a la asistencia lateral en la versión final. Su error no es nulo; la calidad de calibración, oclusión y sincronización debe considerarse al interpretar comparaciones.

<div class="mt-eq">\[e_{p,i}=\sqrt{(x_i-x_i^*)^2+(y_i-y_i^*)^2},\quad MAE=\frac1N\sum_i e_{p,i},\quad RMSE=\sqrt{\frac1N\sum_i e_{p,i}^2}.\]</div>

Los pares de mediciones deben corresponder temporalmente y usar marcos compatibles. El comparador sincroniza aproximadamente por tiempo de recepción (tolerancia 0.15 s), por lo que también puede existir error por asincronía. No debe confundirse un ajuste visual de trayectorias con validación métrica independiente. La comparación no calcula las odometrías: recibe wheel, LiDAR, EKF y VICON por sockets.

### 4.8. Mapas dirigidos para representar carriles

Un mapa geométrico continuo puede discretizarse como un grafo dirigido `G=(V,E)`. Cada nodo contiene posición, rumbo y atributos; cada arista codifica una conexión permitida. A diferencia de una simple nube de puntos, el grafo conserva la conectividad y los sentidos de circulación, incluyendo bifurcaciones. El algoritmo captura recorridos centrados con VICON y remuestrea puntos con separación de 0.05 m. Se fusionan nodos cercanos con orientación compatible, evitando unir carriles contrarios. El radio de fusión es 0.12 m y la diferencia de rumbo máxima 30°.

La curvatura expresa cambio de rumbo por longitud de arco:

<div class="mt-eq">\[\kappa\approx\frac{\operatorname{wrap}(\theta_{i+1}-\theta_{i-1})}{\Delta s}.\]</div>

En una curva circular ideal, `κ=1/R`. El cálculo de distancia a bifurcaciones mediante recorridos de grafo permite identificar regiones en las que la referencia no debe imponer una única trayectoria. Dijkstra calcula caminos mínimos con pesos no negativos; se utiliza para representar distancias de conectividad, no para afirmar un planificador autónomo completo. Se exportan CSV de nodos y aristas, y JSON del mapa; `cargar_mapa_qcar.m` crea `MAPA_QCAR` de cinco columnas `[x,y,theta,kappa,d_cruce]`. El seguidor actual usa los nodos; `MAPA_EDGES` queda disponible para planificación.

<div class="mt-note"><strong>Decisión derivada:</strong> comparar odometrías independientes, desarrollar el EKF y usar un mapa de grafos para manejar bifurcaciones. La dependencia de VICON en el control lateral es una limitación explícita del entorno de laboratorio.</div>

## 5. Predicción e interacción

### 5.1. De la detección a la estimación de riesgo

Reconocer una señal no permite saber si el conductor la respetará. La conducta es temporal: dos personas pueden aproximarse a la misma velocidad, pero una comienza a soltar el acelerador y la otra lo mantiene. El objetivo del predictor es identificar patrones de aproximación asociados a un incumplimiento antes de que ocurra. La intención no es directamente observable; se aproxima mediante señales del vehículo y del mando humano. Por ello la salida se interpreta como puntuación de riesgo aprendida, no como lectura de la mente ni probabilidad necesariamente calibrada.

Se distinguen tres funciones: el detector estima la clase y posición de un elemento vial; el predictor evalúa el comportamiento; el gestor de maniobras decide si solicita una intervención. Esta separación evita que cada caja detectada provoque automáticamente una parada. Para límites de velocidad se utiliza una lógica de señal y PI, no un predictor neuronal de infracción adicional.

### 5.2. Adquisición de datos y definición de pasadas

Los datos de conducción se registran con Host Disk en MAT. El script `exportar_vuelta_csv.m` transforma la matriz a una tabla por instante nominal: tiempo, diez detecciones con siete campos, pose, velocidad, throttle y bandera de dato nuevo cuando está disponible. El registro de entrenamiento y los registros de validación son esquemas distintos. En la revisión final del SLX se encuentra habilitado el registro específico de semáforos, mientras otras ramas de registro permanecen comentadas.

La unidad de análisis es una pasada ante una señal. Los frames contiguos de una pasada presentan correlación temporal: repartirlos aleatoriamente entre entrenamiento y prueba puede inflar el desempeño. Es preferible agrupar por pasada y, para comprobar transferencia, por conductor y sesión. `GroupKFold` separa grupos entre entrenamiento y validación [20]. Se deben estimar los parámetros de normalización usando únicamente el entrenamiento de cada partición.

### 5.3. Ingeniería de características del predictor de señalamientos

El predictor de alto, ceda y glorieta utiliza doce características. Las clases se codifican con indicadores one-hot para evitar imponer un orden numérico entre tipos de señal. Se incorporan variables de posición de la señal y comportamiento dinámico.

| Grupo | Variables | Significado |
|---|---|---|
| Clase | `es_stop`, `es_yield`, `es_round` | Identidad de la señal |
| Geometría | `dist`, `cx` | Distancia y centro horizontal de caja |
| Estado actual | `vel`, `throttle` | Velocidad y petición del conductor |
| Historial del pedal | `thr_media`, `thr_1s`, `thr_max_1s` | Media corta, media y máximo en 1 s |
| Cambio de velocidad | `dvel`, `dvel_1s` | Evolución a 0.5 s y 1 s |

Para una ventana de `n` muestras, una media móvil puede escribirse como:

<div class="mt-eq">\[\overline u_k=\frac1n\sum_{j=0}^{n-1}u_{k-j},\qquad\Delta v_{k,n}=v_k-v_{k-n}.\]</div>

Estas características capturan una parte de la conducta sin implementar una red recurrente. En una ventana nominal de 30 muestras se representa un segundo de control; si la detección se actualiza a menor frecuencia, pueden repetirse observaciones visuales. La variable temporal debe corresponder al mismo reloj que se utiliza en el entrenamiento.

El notebook de señalamientos define etiquetas experimentales por pasada: alto requiere detención con velocidad menor a 0.05 m/s durante al menos 0.5 s, ceda se considera infracción por velocidad de paso superior a 0.50 m/s y glorieta superior a 0.65 m/s. Estos umbrales son de **etiquetado del entrenamiento**; no son idénticos a los criterios de evaluación física del informe final. El gestor del vehículo tampoco reproduce estos umbrales de forma directa. Se deben conservar las tres definiciones por separado para evitar interpretar una coincidencia del predictor como cumplimiento legal.

### 5.4. Predictor de semáforos y comportamiento relativo

En el caso de un semáforo, el cambio de color condiciona cuándo debe mantenerse o detenerse el movimiento. Se investigaron dos representaciones: variables absolutas (velocidad y pedal) y relativas a la conducta previa a ver el semáforo. La segunda busca detectar una reacción y no únicamente un valor de velocidad.

<div class="mt-eq">\[\Delta v_{\mathrm{ref}}=v_k-v_{\mathrm{ref}},\qquad\Delta u_{\mathrm{ref}}=\overline u_k-u_{\mathrm{ref}}.\]</div>

El modelo desplegado usa 13 características: tres indicadores de color, distancia, ancho y alto de caja, tres cambios dinámicos, tiempo visto, tiempo de color y dos diferencias respecto a la referencia. El código considera una referencia previa de 60 pasos, selecciona detecciones válidas y confirma riesgo cuando la salida supera 0.5 durante 15 pasos consecutivos. El tiempo nominal de confirmación es 0.5 s, adicional al tiempo de percepción y de respuesta; no garantiza anticipación suficiente a cualquier velocidad. En verde fuerza la probabilidad a cero. El notebook usa dos vueltas manuales y etiqueta según color y detención; considerar amarillo en la etiqueta de infracción es una convención experimental.

### 5.5. Redes neuronales multicapa y entrenamiento

Una MLP (Multilayer Perceptron) transforma un vector de características a través de capas densas. La estandarización evita que las magnitudes de unas variables dominen solo por unidad física:

<div class="mt-eq">\[z_j=\frac{x_j-\mu_j}{\sigma_j}.\]</div>

Para una arquitectura con dos capas ocultas:

<div class="mt-eq">\[h_1=\operatorname{ReLU}(W_1z+b_1),\qquad h_2=\operatorname{ReLU}(W_2h_1+b_2),\qquad p=\sigma(W_3h_2+b_3).\]</div>
<div class="mt-eq">\[\operatorname{ReLU}(a)=\max(0,a),\qquad\sigma(a)=\frac1{1+e^{-a}}.\]</div>

La sigmoide acota la salida entre cero y uno. El objetivo supervisado de clasificación binaria puede expresarse mediante entropía cruzada, con pesos si se necesita compensar desbalance de clases:

<div class="mt-eq">\[\mathcal L=-\frac1N\sum_i w_{y_i}\big[y_i\ln p_i+(1-y_i)\ln(1-p_i)\big].\]</div>

Adam ajusta los parámetros utilizando estimaciones móviles de primer y segundo momento del gradiente [21]. Durante el desarrollo se compararon reglas de referencia, Random Forest y MLP. Una regla física es un baseline indispensable: si una red más compleja no mejora una métrica, se debe reportar esa diferencia y no atribuir a la complejidad una ventaja automática. El predictor de señalamientos utiliza arquitectura 12→32→16→1; el de semáforos B_relativas 13→32→16→1. Ambos se despliegan como cálculos matriciales y funciones de activación en MATLAB; el primero tiene pesos incrustados y el segundo requiere `modelo_semaforos.mat` mediante `coder.load`.

<div class="mt-flow"><span>Datos por pasada</span><span>Características temporales</span><span>Normalización</span><span>MLP · ReLU</span><span>Sigmoide</span><span>Confirmación temporal</span></div>

### 5.6. Evidencia de validación de los modelos predictivos

Las salidas guardadas en los notebooks permiten comparar alternativas sin confundir validación de aprendizaje con validación del vehículo.

| Predictor / evaluación | Métrica observada |
|---|---:|
| Señalamientos, MLP, F1 por pasada en test | 0.913 |
| Señalamientos, MLP, F1 por pasada en CV | 0.865 ± 0.005 |
| Señalamientos, MLP, F1 por frame en test | 0.830 |
| Semáforos, Random Forest absoluto, F1 macro por pasada | 0.832 ± 0.011 |
| Semáforos, MLP absoluta | 0.803 ± 0.026 |
| Semáforos, Random Forest relativo | 0.816 ± 0.029 |
| Semáforos, MLP relativa seleccionada | 0.789 ± 0.023 |
| Semáforos, regla dvel_ref | 0.860 ± 0.018 |

El F1 macro promedia el F1 de las clases, mientras el F1 de una clase positiva no es necesariamente el mismo indicador. Tampoco se comparan directamente F1 por frame y por pasada. El predictor relativo de semáforos no supera la regla en el conjunto registrado; representa una decisión de desarrollo y una línea de mejora. Para un nuevo conductor se necesitan ensayos con grupos independientes. La anticipación debe medirse con respecto a una línea de alto o evento físico definido; el tiempo hasta perder la señal de vista no equivale necesariamente al tiempo hasta cruzar dicha línea.

### 5.7. Gestión de maniobras, alertas y relación con el control

Una predicción aislada puede variar por ruido, oclusión o cambio de caja. La máquina de estados conserva el contexto de aproximación y requiere confirmación antes de actuar. El gestor longitudinal recibe banderas de alto, ceda, glorieta y semáforo; resuelve prioridades y genera `thr_rna`, luz de paro y estado de intervención. El limitador PI aplica su techo sobre esa salida y el selector de modo determina el mando físico. Esta arquitectura impide que la red neuronal entregue directamente una orden arbitraria al actuador.

Las alertas audibles comunican transiciones, por ejemplo proximidad o maniobra realizada. En el servidor Python se comparan estados actuales y anteriores para evitar repetir continuamente el audio de una misma situación, y se reproducen archivos desde una cola mediante Pygame. El paquete contiene seis estados uint8: cuatro eventos longitudinales, asistencia de carril y velocidad. En el SLX final la entrada de estado de carril está sustituida por constante cero; por tanto, se distingue la capacidad del script de la conexión activa.

### 5.8. Reconocimiento automático de voz con Whisper

El reconocimiento automático de voz (ASR) convierte una señal acústica en texto. Whisper utiliza una arquitectura Transformer de codificador–decodificador entrenada mediante supervisión a gran escala [22]. A partir de una representación tiempo–frecuencia del audio, estima secuencialmente tokens de texto. El mecanismo de atención permite relacionar información de diferentes instantes.

<div class="mt-eq">\[\operatorname{Attention}(Q,K,V)=\operatorname{softmax}\!\left(\frac{QK^T}{\sqrt{d_k}}\right)V.\]</div>

La representación general de la señal puede obtenerse mediante transformada de Fourier de tiempo corto y filtros Mel; esa extracción ocurre en el modelo, no es una CNN personalizada programada por el equipo. La inferencia se consume a través de la API de Groq con `whisper-large-v3-turbo` [23]. Whisper es ASR; no se utiliza como un modelo generativo libre que decide la maniobra vehicular. El texto se normaliza y se interpreta con un conjunto restringido de comandos.

| Componente | Implementación del proyecto |
|---|---|
| Captura de audio | `sounddevice`, mono a 16 kHz |
| Segmentación | Bloques de 0.03 s; detección de actividad por nivel de señal y ruido |
| Activación | Palabra «copiloto» / «oye copiloto» |
| Ventana de orden | 4 s |
| Transcripción | Groq API con Whisper Large v3 Turbo |
| Interpretación | Reglas, normalización de texto y comandos permitidos |
| Respuesta audible | Edge TTS, voz es-MX-DaliaNeural y caché de audio |
| Alternativa física | Botón 4 del volante |
| Comunicación | TCP 18130 para pulsos, 18131 para modo |

<div class="mt-flow"><span>Micrófono</span><span>Detección de frase</span><span>Whisper vía Groq</span><span>Comando validado</span><span>Modo TCP</span><span>Confirmación audible</span></div>

La inferencia remota introduce dependencia de internet; los errores de transcripción y latencia deben evaluarse en términos de comandos ejecutados correctamente y falsos cambios de modo, no únicamente de Word Error Rate. Una respuesta TTS confirma la acción solicitada, pero no sustituye verificar el enlace o el modo recibido por Simulink. El heartbeat del servidor se envía cada 0.1 s. El gestor del modelo utiliza el estado TCP y datos nuevos para controlar la vigencia del modo; un valor nominal de 2 denominado autónomo en el script no certifica automatización autónoma. La arquitectura del actuador solo distingue asistencia respecto a manual mediante el umbral del selector.

### 5.9. Plataformas a escala para validar tecnologías de conducción

El Quanser QCar de primera generación es una plataforma abierta de investigación y enseñanza con Jetson TX2, RealSense D435, LiDAR, medición inercial y entradas/salidas para adquisición y control [24,25]. Su disponibilidad permite desarrollar algoritmos utilizando sensores y actuadores reales, con riesgo físico acotado respecto a ensayos en calles públicas. La escala 1:10 permite reproducir geometría vial, pero el escalamiento dinámico no es automático: masa, fricción, potencia, aceleración, latencia relativa, radio de giro y percepción cambian. Se pueden estudiar funciones y consistencia de integración, no extrapolar resultados cuantitativos a un vehículo comercial.

El testbed incorpora seis señalamientos verticales (uno alto, dos ceda, una glorieta y dos límites) y cuatro semáforos. El equipo desarrolló modelos CAD en Inventor y firmware diferenciado de cuatro ESP32. El panel Flask ejecutado mediante `app.py` controla colores y secuencias individuales por HTTP/JSON; la interfaz HTML/CSS/JS muestra estados y configuración. Los semáforos constituyen infraestructura de generación de escenarios: el ADAS observa sus luces por cámara, no recibe directamente sus estados por la API del panel. El sistema VICON se utiliza para crear referencias de posición y mapa, con un volumen de captura calibrado. El volante físico y pedales permiten que un humano intervenga y mantenga la responsabilidad de supervisión.

<div class="mt-note"><strong>Decisión derivada:</strong> construir un sistema con conductor en el lazo, datos temporales, modelos de aprendizaje, control determinista, alertas y una infraestructura programable de pruebas. Separar los resultados de detección, predicción y validación física evita atribuir al sistema una seguridad no demostrada.</div>

## 6. Fundamentos transversales para la integración ciberfísica

### 6.1. Distribución de cómputo y tiempo de ejecución

Un sistema ciberfísico integra procesos físicos y computacionales mediante realimentación. En este proyecto, la ejecución nominal de Simulink/QUARC utiliza `ode3` y paso fijo 1/30 s. Cada ciclo debe manejar datos de diferentes tasas: encoder y control, cámara, LiDAR, poses VICON y comandos humanos. Una muestra repetida no equivale a una observación independiente. Las banderas de dato nuevo y temporización permiten distinguir actualizaciones, aunque no todos los algoritmos consumen esa bandera de la misma manera.

La comunicación TCP preserva el orden de bytes, no las fronteras de mensajes. Los receptores deben reconstruir encabezados, longitudes o delimitadores; un `recv` puede entregar parte de un paquete o varios. QUARC proporciona Stream Client y herramientas de comunicación [26]. La arquitectura distribuye la inferencia y el ICP en Python, las funciones de control en Simulink, la adquisición de VICON en un equipo con SDK y el control de semáforos en un panel separado.

| Puerto | Datos | Función |
|---|---|---|
| 18006 / 18007 | JPEG / 60 float32 | Visión y detección |
| 18001 | 3 doubles | Pose VICON hacia Simulink |
| 18003 / 18004 / 18005 | 3 doubles por pose | Wheel, VICON y EKF al comparador |
| 18020 / 18021 | 4332 bytes / 6 doubles | Escaneo e incremento ICP |
| 18000 | 3 doubles | Pose LiDAR al comparador |
| 18130 / 18131 | 1 double | Pulsos y modo de manejo |
| 18120 | 6 uint8 | Alertas |
| 5000 / 80 | HTTP y JSON | Panel Flask y ESP32, respectivamente |

La latencia extremo a extremo se descompone de manera conceptual en:

<div class="mt-eq">\[T_{e2e}=T_{captura}+T_{pre}+T_{red\,ida}+T_{inferencia}+T_{post}+T_{red\,vuelta}+T_{control}+T_{actuacion}.\]</div>

Los componentes pueden solaparse y su suma depende de cómo se definan los instantes. Se recomienda registrar timestamps con reloj compatible y reportar percentiles y tasa de datos nuevos, no solo media o FPS. Los retardos del servicio de voz no pertenecen al lazo de control de alta frecuencia.

### 6.2. Recursos de ingeniería utilizados

| Recurso | Función en el desarrollo | Evidencia o dependencia |
|---|---|---|
| Quanser QCar 1 / Jetson TX2 | Adquisición, ejecución embarcada y actuación | Modelo SLX, prueba física |
| RealSense D435 | Imagen y profundidad | `RGB`, `Depth`, `addDepth` |
| LiDAR 2D | Escaneos para odometría | `lidar_odometry.py` |
| Encoder e IMU | Velocidad y orientación incremental | `odometria_encoder_gyro`, `corregir_imu` |
| Volante y pedales | Entrada humana y cambio de modo | `adaptador_qcar`, `detectar_boton4` |
| VICON y SDK | Pose externa, mapa y referencia de evaluación | `vicon.py`, `qcar_map2.py` |
| MATLAB, Simulink, QUARC | Integración de datos, control y ejecución hardware | `QCar1_hardware_deteciones4(6).slx` |
| Python, NumPy, SciPy, Matplotlib | Servicios, optimización y visualización | Scripts descargables |
| OpenCV, ONNX Runtime y CUDA | Procesamiento e inferencia | `servidor_qcar_best2_jpeg.py`, ONNX externo |
| Roboflow, Colab, Ultralytics | Preparación y entrenamiento visual | Notebook de detección |
| Notebooks de aprendizaje | Selección y evaluación de características | Dos notebooks de predicción, CSV externos |
| Groq, Whisper, Edge TTS, Pygame | Reconocimiento y reproducción de voz | Scripts, credencial local y audios |
| Autodesk Inventor | Diseño de elementos viales | IPT, GLB y renders |
| Arduino, ESP32, Flask, HTML, CSS, JS | Generación de escenarios semafóricos | Firmwares, `app.py`, plantilla y configuración |
| Wi-Fi, TCP/IP, HTTP, JSON | Comunicación de procesos y dispositivos | Contratos y diagramas de interfaces |
| GitHub Pages y Just the Docs | Publicación y transferencia de documentación | Repositorio del proyecto |

No todos los recursos son parte del QCar ni todos se ejecutan simultáneamente en el mismo equipo. Los binarios ONNX y MAT, los CSV de mapa/dataset y audios no están todos incluidos entre los archivos entregados; son dependencias de reproducción que deben recuperarse de las fuentes del proyecto. No se publican credenciales Wi-Fi ni API keys.

### 6.3. De la investigación a la implementación y a la prueba

| Conocimiento investigado | Decisión técnica | Evidencia de implementación | Validación que corresponde |
|---|---|---|---|
| Normativa y riesgo de principiantes | Seis escenarios medibles | Pista anotada, CAD, protocolo | Oportunidades e incumplimientos por escenario |
| SAE, ISA, AEB, LKA y control compartido | Separación longitudinal/lateral y modo humano | PI, Stanley, switches, luces | Comparación A/B/C; intervenciones falsas |
| CNN, YOLO, ONNX y profundidad | Detector RGB-D con inferencia externa | Notebook, servidor, matriz 7 × 10 | mAP, recall, distancia y latencia |
| Wheel, IMU, LiDAR y VO | Estimaciones incrementales independientes | Funciones y script ICP; VO comentada | Error de pose y deriva |
| EKF y VICON | Corrección relativa con clones y referencia óptica | `ekf_fusion`, comparador | RMSE, MAE y sincronización |
| Grafos y cinemática | Selección de nodo y error de carril | `MAPA_QCAR`, `adas_carril` | Error lateral, cruces, bifurcaciones |
| Predicción de comportamiento | MLP y confirmación temporal | Notebooks y funciones RNA | F1 por pasada, baseline y anticipación |
| Voz e interacción | Comandos delimitados y botón | Asistente TCP y cola de alertas | Exactitud de comandos, latencia y recuperación |
| Plataforma experimental | Validación física en un entorno limitado | QCar, semáforos y registros | Protocolo reproducible, no homologación |

La metodología describe cómo se encadenaron estas decisiones durante el desarrollo, y las páginas técnicas permiten consultar algoritmos, capturas y archivos. Véanse [Objetivos y metodología]({{ '/docs/metodologia.html' | relative_url }}), [Arquitectura en Simulink]({{ '/docs/arquitectura.html' | relative_url }}) y [Plataforma y pista]({{ '/docs/pista.html' | relative_url }}).

## Referencias bibliográficas y técnicas

Las referencias numeradas sustentan los fundamentos generales y se diferencian de las fuentes primarias del equipo. Los valores de implementación se vinculan a los archivos y resultados originales; no se han vuelto a entrenar modelos ni ejecutado pruebas físicas durante la elaboración de este capítulo.

1. Organización Mundial de la Salud (2023). [Informe sobre la situación mundial de la seguridad vial 2023](https://www.who.int/es/publications/i/item/9789240086517).
2. Consejería Jurídica de la Ciudad de México. [Reglamento de Tránsito de la Ciudad de México, portal oficial](https://data.consejeria.cdmx.gob.mx/index.php/articulo-leyes-y-reglamentos/28-reglamentos/1029-reglamento-de-transito-del-distrito-federal).
3. SEMOVI. [Preguntas frecuentes sobre Fotocívicas](https://www.semovi.cdmx.gob.mx/tramites-y-servicios/vehiculos-particulares/fotocivicas/preguntas-frecuentes-sobre-fotocivicas).
4. SSC CDMX (2025). [Infracciones Fotocívicas, enero–junio de 2025](https://www.ssc.cdmx.gob.mx/storage/app/media/Transito/Actualizaciones/Infracciones-Fotocivicas-062025.pdf).
5. NHTSA (2023). [Countermeasures That Work: Understanding the Problem](https://www.nhtsa.gov/book/countermeasures-that-work/young-drivers/understanding-problem) y [Hazard Perception Training](https://www.nhtsa.gov/book/countermeasures-that-work/young-drivers/countermeasures/other-strategies-behavior-change).
6. SAE International (2021). [J3016_202104: Taxonomy and Definitions for Terms Related to Driving Automation Systems for On-Road Motor Vehicles](https://doi.org/10.4271/J3016_202104).
7. SAE International (2026). [Taxonomía de automatización, revisión J3016_202609 y nivel 2](https://saemobilus.sae.org/topics/electrical-electronics-and-avionics/automation/driving-automation/level-2-partial-driving-automation).
8. NHTSA. [Driver Assistance Technologies](https://www.nhtsa.gov/vehicle-safety/driver-assistance-technologies).
9. Comisión Europea (2021). [Reglamento Delegado (UE) 2021/1958, requisitos técnicos de ISA](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=celex%3A32021R1958).
10. Thrun, S. et al. (2006). Stanley: The robot that won the DARPA Grand Challenge. *Journal of Field Robotics*, 23, 661–692. [DOI](https://doi.org/10.1002/rob.20147).
11. Mulder, M., Abbink, D. A. y Boer, E. R. (2012). Sharing control with haptics: seamless driver support from manual to automatic control. *Human Factors*. [DOI](https://doi.org/10.1177/0018720812443984).
12. Ultralytics. [YOLOv8](https://docs.ultralytics.com/models/yolov8).
13. Ultralytics. [YOLO Performance Metrics](https://docs.ultralytics.com/guides/yolo-performance-metrics/).
14. ONNX. [Open Neural Network Exchange: Introduction](https://onnx.ai/onnx/intro/).
15. ONNX Runtime. [CUDA Execution Provider](https://onnxruntime.ai/docs/execution-providers/CUDA-ExecutionProvider.html).
16. Censi, A. (2008). An ICP variant using a point-to-line metric. *IEEE International Conference on Robotics and Automation*. [Registro institucional](https://authors.library.caltech.edu/records/vcxzb-61e65).
17. MathWorks. [Visual SLAM with RGB-D Camera](https://www.mathworks.com/help/vision/ug/visual-slam-with-an-rgbd-camera.html).
18. MathWorks. [Extended and Unscented Kalman Filter Algorithms for Online State Estimation](https://www.mathworks.com/help/control/ug/extended-and-unscented-kalman-filter-algorithms-for-online-state-estimation.html).
19. Vicon. [Robot Tracking with Motion Capture for Robotics](https://www.vicon.com/applications/engineering/robotics/).
20. Scikit-learn. [GroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html).
21. Kingma, D. P. y Ba, J. (2015). Adam: A Method for Stochastic Optimization. [arXiv:1412.6980](https://arxiv.org/abs/1412.6980).
22. Radford, A. et al. (2023). Robust Speech Recognition via Large-Scale Weak Supervision. *ICML*, PMLR 202, 28492–28518. [Artículo](https://proceedings.mlr.press/v202/radford23a.html).
23. Groq. [Speech to Text](https://console.groq.com/docs/speech-to-text) y [Whisper Large v3 Turbo](https://console.groq.com/docs/model/whisper-large-v3-turbo).
24. Quanser. [QCar de primera generación](https://www.quanser.com/products/qcar/).
25. Quanser. [QCar: QUARC Data Acquisition Card Support](https://docs.quanser.com/quarc/documentation/qcar.html).
26. Quanser. [Stream Client: QUARC Targets Library](https://docs.quanser.com/quarc/documentation/stream_client_block.html).

### Fuentes propias del proyecto

- Iturbe Rebolledo, E. y Márquez Esqueda, D. (2026). *Desarrollo de un sistema de asistencia a la conducción nivel 2 para la prevención de infracciones viales en conductores principiantes en CDMX*. Proyecto terminal, Universidad Iberoamericana, 30 de noviembre de 2026.
- Modelo `QCar1_hardware_deteciones4(6).slx`, funciones MATLAB extraídas y scripts Python del equipo.
- Notebooks `Q_car_detection_2026_v2`, `Prediccion_infracciones_senalamientos_v3` y `Prediccion_infracciones_semaforos_v1`, resultados guardados.
- Modelos Inventor, archivos GLB, firmwares de cuatro ESP32 y aplicación de control de semáforos.
- [Repositorio del proyecto](https://github.com/emanuelIbimcs27/Sistema-de-Asistencia-a-la-conducci-n).
