---
layout: default
title: Marco teórico
parent: Reporte
nav_order: 20
---

# Marco teórico

Al acercarse a un alto, el QCar debe resolver tres preguntas distintas. La cámara permite identificar la señal. El predictor estima si la aproximación se parece a una pasada con infracción. El control decide cuánto modificar el mando del conductor. Esta distinción guía la lectura de los cinco temas de la lámina 11 de *Proyecto Terminal V4* y de las pruebas en pista.

## Seguridad vial y conductores principiantes

En la CDMX, el artículo 9 del Reglamento de Tránsito regula la velocidad y da prioridad al límite señalizado. El artículo 10 aborda las preferencias de paso en intersecciones, incluidas las reguladas por semáforos y las glorietas. Esta distinción corrige la atribución del semáforo al artículo 9 en la lámina 15. La pista traduce las situaciones a maniobras medibles. Por ejemplo, detenerse dos segundos ante el alto es una **decisión del protocolo experimental**. En la glorieta se observa la reducción de velocidad del QCar. Evaluar si realmente cedió ante otro vehículo requeriría instrumentar ese encuentro. [Reglamento de Tránsito, portal oficial](https://data.consejeria.cdmx.gob.mx/index.php/articulo-leyes-y-reglamentos/28-reglamentos/1029-reglamento-de-transito-del-distrito-federal) · [Texto del reglamento, SSC](https://www.ssc.cdmx.gob.mx/storage/app/media/Transito/Actualizaciones/Reglamento-de-Transito-CDMX.pdf).

El programa Fotocívicas registra mediante sistemas tecnológicos conductas como exceder la velocidad o pasar un semáforo en rojo. En el laboratorio interesa un momento anterior, cuando todavía queda distancia para intervenir. La inexperiencia puede dificultar la identificación anticipada de peligros y la valoración del riesgo. Esto explica la elección del usuario objetivo. Para atribuir una mejora a la asistencia en conductores principiantes harían falta participantes caracterizados por experiencia, recorridos comparables y un indicador por oportunidad de infracción. [SEMOVI, Fotocívicas](https://www.semovi.cdmx.gob.mx/tramites-y-servicios/vehiculos-particulares/fotocivicas/preguntas-frecuentes-sobre-fotocivicas) · [Carta Europea de la Seguridad Vial, factores de riesgo](https://road-safety-charter.ec.europa.eu/resources-knowledge/media-and-press/risks-young-drivers).

## Automatización y control compartido

La clasificación SAE J3016 se aplica a la función que está activa y a sus condiciones de uso. En nivel 1, la función asiste de forma sostenida el movimiento lateral o el longitudinal. En nivel 2 interviene de forma sostenida en ambos y el conductor supervisa el entorno y responde cuando se necesita. Una alarma o un frenado puntual por sí solos son insuficientes para clasificar una función como nivel 2. El proyecto adopta esta distribución de responsabilidades como objetivo de diseño en la pista. El cambio de modo por voz o botón y la corrección progresiva del volante hacen observable quién tiene autoridad sobre el mando en cada ensayo. [SAE J3016, edición empleada en la presentación](https://saemobilus.sae.org/standards/j3016_202104-taxonomy-definitions-terms-related-driving-automation-systems-road-motor-vehicles) · [Mulder, Abbink y Boer, control compartido con un conductor](https://pubmed.ncbi.nlm.nih.gov/23156623/).

| Función de referencia | Qué observa o modifica | Cómo se relaciona con la pista |
|---|---|---|
| ISA, asistencia inteligente de velocidad | Relaciona la velocidad del vehículo con el límite aplicable y da retroalimentación al conductor. | El QCar reconoce las señales 20 y 50 y limita el acelerador que solicita el conductor. |
| AEB, frenado automático de emergencia | Interviene ante una colisión frontal inminente para evitarla o mitigarla. | El sistema de la pista interviene ante señalización. Ensayar una parada ante rojo verifica una respuesta distinta de una prueba AEB con un obstáculo. |
| Asistencia de carril | Una advertencia informa sobre una salida del carril. La asistencia activa puede corregir la dirección. | La pose y el mapa permiten estimar el error lateral y combinar el giro del conductor con la corrección. |

Las definiciones comerciales provienen de [NHTSA, tecnologías de asistencia](https://www.nhtsa.gov/vehicle-safety/driver-assistance-technologies) · [Reglamento UE 2019/2144, definiciones de los sistemas](https://eur-lex.europa.eu/legal-content/es/ALL/?uri=CELEX%3A32019R2144).

## Percepción, despliegue y métricas

YOLOv8 detecta objetos mediante cajas y puntuaciones de clase. En el proyecto se reconoce la apariencia de la señal en la imagen. La geometría de la caja, la distancia y el movimiento del vehículo dan contexto a las decisiones posteriores. El modelo exportado a ONNX conserva su grafo de inferencia. El servidor Python carga ese grafo en ONNX Runtime, recibe imágenes JPEG y devuelve las detecciones a Simulink. Decodificar la imagen, preprocesarla, ejecutar la red y transmitir los resultados son etapas distintas. El tiempo por imagen que reporta el entrenamiento cubre un alcance diferente del tiempo transcurrido entre captar la escena y aplicar un mando. [Ultralytics, YOLOv8](https://docs.ultralytics.com/es/models/yolov8) · [ONNX Runtime, inferencia](https://onnxruntime.ai/inference).

| Métrica | Lectura en este proyecto |
|---|---|
| IoU | Área de intersección de la caja predicha y la caja anotada, dividida entre su área de unión. Mide qué tan bien se localizó la señal. |
| Precisión y sensibilidad (*recall*) | La precisión indica qué fracción de las detecciones fue correcta. La sensibilidad indica qué fracción de los objetos anotados se encontró. |
| mAP50 y mAP50–95 | AP resume la curva precisión–sensibilidad de una clase. mAP50 promedia las AP entre clases a IoU 0.50. mAP50–95 promedia además diez umbrales de IoU de 0.50 a 0.95. |
| F1 por pasada | Media armónica de precisión y sensibilidad para las alarmas del predictor. La unidad es el encuentro con la señal. Un mismo encuentro puede ocupar muchos cuadros. |

Una señal puede detectarse correctamente y aun así producirse una intervención tardía. Por ello conviene leer la evaluación del detector junto con la del predictor y la del recorrido completo. [Ultralytics, métricas de rendimiento](https://docs.ultralytics.com/es/guides/yolo-performance-metrics/).

## Localización, fusión sensorial y mapa

La pose planar se expresa como posición `(x, y)` y orientación `θ`. Para comparar dos trayectorias deben referirse al mismo origen, orientación de ejes, unidades y tiempo. Un giro constante entre marcos puede parecer un gran error al final de una recta, incluso si se midió bien la distancia recorrida.

| Fuente | Procedimiento y límite |
|---|---|
| Odometría por ruedas | El encoder aporta avance. Un modelo de bicicleta combina velocidad, dirección y distancia entre ejes para integrar la pose. El deslizamiento o un sesgo de dirección se acumulan al integrar. [MathWorks, modelo cinemático de bicicleta](https://www.mathworks.com/help/robotics/ref/bicyclekinematicmodel.html) |
| Odometría LiDAR | ICP alterna la asociación de puntos entre barridos y la estimación del movimiento. En el script del QCar se minimiza en 2D la distancia de los puntos a las rectas locales de referencia. La pérdida de Huber reduce la influencia de residuos grandes. Un tramo largo con paredes paralelas puede aportar poca información sobre el avance. [Open3D, registro robusto](https://open3d.org/docs/latest/tutorial/t_pipelines/t_robust_kernel.html) |
| Odometría visual RGB-D | La imagen de color aporta apariencia y la profundidad aporta geometría métrica. Al alinear observaciones sucesivas se estima el cambio de pose. La textura escasa o la profundidad inválida reducen las correspondencias útiles. La lámina 11 la incluye como fundamento. Las cuatro trayectorias comparadas en el proyecto son Vicon, LiDAR, ruedas y EKF. [Open3D, odometría RGB-D](https://open3d.org/docs/latest/tutorial/pipelines/rgbd_odometry.html) |
| IMU y EKF | El giróscopo mide velocidad angular. El EKF predice el estado y su incertidumbre, linealiza los modelos y corrige la estimación según el residuo y la incertidumbre de cada observación. Un sesgo de giro integrado produce deriva de rumbo. El desempeño se contrasta con una referencia externa. [MathWorks, algoritmos de filtrado extendido](https://www.mathworks.com/help/control/ug/extended-and-unscented-kalman-filter-algorithms-for-online-state-estimation.html) |
| Vicon | Un sistema óptico externo sigue el cuerpo rígido definido en el laboratorio. El proyecto emplea su pose para trazar el mapa y como referencia para evaluar las estimaciones. La visibilidad de los marcadores y la calibración afectan la medición. [Vicon, seguimiento de robots](https://www.vicon.com/applications/engineering/robotics/) |

**Mapa de carriles.** Un grafo dirigido representa las continuaciones posibles de un tramo mediante nodos y aristas con sentido. En una bifurcación, dos trayectos pueden pasar cerca del mismo punto con rumbos distintos. De ahí que el sistema del QCar considere posición, orientación y giro solicitado al elegir una referencia. En este proyecto el mapa se registra con Vicon, se exporta a archivos y se carga en Simulink antes del recorrido. Lanelet2 documenta un ejemplo de representación de relaciones topológicas entre carriles. El proyecto construye su propio grafo. [Lanelet2, relaciones entre carriles](https://github.com/fzi-forschungszentrum-informatik/Lanelet2/blob/master/lanelet2_routing/README.md).

## Predicción, voz y validación a escala

**Predicción de una infracción.** La aproximación a una señal cambia con el tiempo. Dos vehículos a la misma distancia de un alto pueden tener distinta probabilidad de incumplimiento si uno ya soltó el pedal y el otro mantiene la velocidad. Los predictores del proyecto usan variables del vehículo, la detección y cambios recientes para estimar una etiqueta observada por pasada. La «intención» se interpreta operacionalmente como un patrón de conducción asociado al desenlace. Jain y colaboradores ilustran el problema de anticipar una maniobra usando información previa y contexto. Su tarea y sus datos difieren de los de la pista. [Jain et al., ICCV 2015](https://openaccess.thecvf.com/content_iccv_2015/papers/Jain_Car_That_Knows_ICCV_2015_paper.pdf).

**Interacción por voz.** Whisper convierte audio en texto. En el proyecto, Groq ejecuta `whisper-large-v3-turbo`. El programa busca «copiloto», interpreta un conjunto acotado de órdenes y responde con audio. El botón del volante ofrece otra entrada para cambiar el modo. Las alertas de tráfico recorren desde Simulink hasta el reproductor. Simulink comunica el estado por TCP y el reproductor elige el archivo correspondiente. Tres medidas diferentes permitirían evaluar la interfaz. Se contarían los aciertos al transcribir y al interpretar la orden. También se mediría el tiempo hasta confirmar el cambio de modo. [OpenAI, Whisper](https://openai.com/index/whisper/) · [Groq, transcripción de audio](https://console.groq.com/docs/speech-to-text).

**Plataforma a escala.** El Quanser QCar permite repetir escenarios físicos con cámara, LiDAR, sensado inercial y actuadores en un espacio controlado. En una escala geométrica 1:10, 20 km/h equivalen a 0.556 m/s al dividir la velocidad en m/s entre diez. Si se reducen distancia y velocidad por el mismo factor, se conserva el tiempo de aproximación. La adherencia de las ruedas, la respuesta del motor, los retardos de red y la reacción humana requieren medición propia. Por eso la comparación entre modo manual y asistido describe el desempeño bajo las condiciones de la pista. [Quanser, QCar de primera generación](https://www.quanser.com/products/qcar/).
