---
layout: default
title: "Contexto y problemática"
nav_order: 1
parent: "Reporte"
---

# Contexto y problemática

<p class="q-kicker">Proyecto terminal · Seguridad vial · CDMX</p>

La conducción urbana exige interpretar señales, anticipar conflictos en intersecciones, regular la velocidad y mantener una trayectoria segura, mientras se interactúa con otros usuarios de la vía. Estas tareas requieren coordinación motriz, atención visual y capacidad de decisión. Durante el aprendizaje, parte de los recursos de atención se destina todavía al manejo de los mandos, por lo que la identificación anticipada de riesgos puede resultar más difícil.

Este proyecto aborda el desarrollo de un sistema avanzado de asistencia a la conducción (ADAS) orientado a prevenir determinadas infracciones viales mediante percepción del entorno, predicción del comportamiento e intervención sobre los mandos de un vehículo a escala. El propósito es apoyar al conductor sin sustituir su responsabilidad, ni confundir asistencia con conducción autónoma.

<style>
.ctx-hero{background:#193b49;color:#fff;padding:1.45rem 1.6rem;border-radius:12px;margin:1.4rem 0}.ctx-hero p{color:#e4edf0;margin:.35rem 0}.ctx-hero strong{color:#fff}.ctx-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.8rem;margin:1.2rem 0}.ctx-stat{border:1px solid #dce4e7;background:#f7fafb;border-radius:10px;padding:1rem;color:#233843}.ctx-stat strong{display:block;font-size:1.5rem;line-height:1.2;color:#28616b}.ctx-stat span{display:block;font-size:.82rem;margin-top:.4rem}.ctx-note{border-left:4px solid #28616b;background:#edf5f5;color:#233843;padding:.8rem 1rem;margin:1.2rem 0}.ctx-chart{border:1px solid #dce4e7;border-radius:12px;padding:1.15rem;background:#fff;color:#233843;margin:1.3rem 0}.ctx-row{margin:0 0 .9rem}.ctx-label{display:flex;justify-content:space-between;gap:.5rem;font-size:.83rem;flex-wrap:wrap}.ctx-track{height:13px;background:#edf1f3;border-radius:4px;overflow:hidden;margin-top:.3rem}.ctx-fill{height:100%;background:#28616b;min-width:0}.ctx-fill-main{background:#aa3046}.ctx-caption{font-size:.78rem;color:#526671;line-height:1.5}.ctx-flow{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:.6rem;margin:1.2rem 0}.ctx-stage{border:1px solid #c6dadd;border-top:4px solid #28616b;border-radius:8px;padding:.8rem;color:#233843;background:#f7fafb;font-size:.84rem}.ctx-stage strong{display:block;margin-bottom:.35rem}@media(max-width:650px){.ctx-grid,.ctx-flow{grid-template-columns:1fr}.ctx-stat strong{font-size:1.35rem}}
</style>

<div class="ctx-hero"><p><strong>Enfoque de investigación</strong></p><p>Pasar de identificar una conducta incorrecta después de que ocurre a reconocer las condiciones que podrían producirla y brindar asistencia antes de que se materialice.</p></div>

## 1. Problemática de la seguridad vial a nivel mundial

La seguridad vial es un problema de salud pública que involucra al comportamiento humano, el diseño de las vías, la seguridad de los vehículos y la respuesta institucional. La Organización Mundial de la Salud (OMS) estima aproximadamente 1.19 millones de fallecimientos anuales por siniestros de tránsito en su informe de 2023, basado en estimaciones de mortalidad de 2021 [1]. La prevención requiere un enfoque integral: infraestructura segura, formación, regulación, fiscalización y tecnologías vehiculares.

La velocidad es especialmente relevante porque modifica el tiempo disponible para reaccionar y las consecuencias de un impacto. Para una masa constante, la energía cinética del vehículo es proporcional al cuadrado de la velocidad:

**Energía cinética:** E = ½ m v².

En un modelo ideal, suponiendo igual masa, circular a 50 km/h implica 6.25 veces la energía cinética de circular a 20 km/h. Esto no constituye una predicción directa de lesiones, ni de la dinámica del QCar. Ilustra por qué controlar la velocidad tiene relevancia física y preventiva.

La distancia recorrida durante el tiempo de reacción es d = v · t. Por ejemplo, con un tiempo ilustrativo de reacción de un segundo, un vehículo a 20 km/h recorre 5.56 m y uno a 50 km/h recorre 13.89 m antes de iniciar una respuesta. Las distancias de frenado reales dependen también del vehículo, la adherencia y la desaceleración. La OMS reconoce la velocidad como un factor de riesgo importante [2].

## 2. Contexto nacional: México

En México, el INEGI genera la Estadística de Accidentes de Tránsito Terrestre en Zonas Urbanas y Suburbanas (ATUS) a partir de registros administrativos de las autoridades informantes. Esta base permite estudiar ubicación, clase de siniestro, condiciones y consecuencias, dentro de su cobertura [3]. No debe confundirse con un registro de infracciones: un incumplimiento de tránsito puede existir sin que ocurra un siniestro, y un siniestro puede tener múltiples factores asociados.

Para el proyecto interesa especialmente la etapa previa a una posible infracción, pues ofrece una oportunidad de intervenir mediante asistencia al conductor. La prevención tecnológica no sustituye la infraestructura, la educación vial ni el cumplimiento de las normas. Se plantea como una medida complementaria, cuya utilidad debe comprobarse mediante experimentos.

## 3. Problemática en la Ciudad de México

En la CDMX coexisten vehículos particulares, transporte público, personas a pie y usuarios de movilidad no motorizada. Las intersecciones, los cambios de límite de velocidad y la necesidad de identificar prioridades de paso generan situaciones de conducción que demandan decisiones oportunas.

El programa Fotocívicas registra incumplimientos mediante dispositivos tecnológicos y establece consecuencias conforme al marco aplicable [4]. El informe de la Secretaría de Seguridad Ciudadana (SSC) correspondiente a enero–junio de 2025 permite identificar la relevancia relativa de los motivos de sanción dentro de ese registro [5].

<div class="ctx-grid">
<div class="ctx-stat"><strong>1,811,431</strong><span>Sanciones registradas por la SSC, enero–junio de 2025.</span></div>
<div class="ctx-stat"><strong>1,185,257</strong><span>Registros asociados al exceso de velocidad.</span></div>
<div class="ctx-stat"><strong>65.4 %</strong><span>Proporción de sanciones por exceso de velocidad respecto al total del periodo.</span></div>
</div>

### 3.1. Distribución por motivo de sanción

| Motivo de sanción | Registros | Participación |
|---|---:|---:|
| Exceso de velocidad | 1,185,257 | 65.43 % |
| Invasión del área de espera para bicicletas o motocicletas | 216,637 | 11.96 % |
| Invasión de carriles de transporte público | 185,623 | 10.25 % |
| Invasión de cruces peatonales | 142,823 | 7.88 % |
| Incumplimiento de la luz roja del semáforo | 80,295 | 4.43 % |
| Invasión de carril exclusivo para vehículos no motorizados | 796 | 0.04 % |
| **Total** | **1,811,431** | **100 %** |

<div class="ctx-chart" role="img" aria-label="Distribución de sanciones Fotocívicas por motivo. Exceso de velocidad 65.43 por ciento; área de espera 11.96; carril de transporte público 10.25; cruce peatonal 7.88; semáforo 4.43; carril no motorizado 0.04.">
<div class="ctx-row"><div class="ctx-label"><strong>Exceso de velocidad</strong><span>65.43 %</span></div><div class="ctx-track"><div class="ctx-fill ctx-fill-main" style="width:65.43%"></div></div></div>
<div class="ctx-row"><div class="ctx-label"><span>Área de espera</span><span>11.96 %</span></div><div class="ctx-track"><div class="ctx-fill" style="width:11.96%"></div></div></div>
<div class="ctx-row"><div class="ctx-label"><span>Carril de transporte público</span><span>10.25 %</span></div><div class="ctx-track"><div class="ctx-fill" style="width:10.25%"></div></div></div>
<div class="ctx-row"><div class="ctx-label"><span>Cruce peatonal</span><span>7.88 %</span></div><div class="ctx-track"><div class="ctx-fill" style="width:7.88%"></div></div></div>
<div class="ctx-row"><div class="ctx-label"><span>Semáforo rojo</span><span>4.43 %</span></div><div class="ctx-track"><div class="ctx-fill" style="width:4.43%"></div></div></div>
<div class="ctx-row"><div class="ctx-label"><span>Carril no motorizado</span><span>0.04 %</span></div><div class="ctx-track"><div class="ctx-fill" style="width:.04%"></div></div></div>
<p class="ctx-caption">Figura 1. Elaboración propia con datos de la SSC CDMX [5]. Las barras representan porcentajes del total de sanciones; las diferencias de redondeo explican que la suma visible no sea exactamente 100 %.</p>
</div>

En conjunto, el exceso de velocidad y el incumplimiento del semáforo representan 1,265,552 registros, aproximadamente 69.86 % del total. Esto respalda la selección de estas dos situaciones para el prototipo. Las otras conductas del proyecto —alto, ceda el paso, glorieta y mantenimiento de carril— responden además a necesidades de anticipación y control en el entorno experimental, no a una equivalencia exacta con las categorías de Fotocívicas.

<div class="ctx-note"><strong>Interpretación de los datos.</strong> El informe contiene sanciones cívicas y económicas, no un conteo de accidentes, personas únicas ni conductores principiantes. Las cifras dependen de la cobertura de los dispositivos y del proceso de validación de las infracciones. No es válido atribuir el total a la inexperiencia ni inferir una tasa de riesgo poblacional sin conocer la exposición y las características de los conductores. Se conserva el periodo de referencia del proyecto; no se presenta como el dato más reciente disponible.</div>

## 4. Conductores principiantes y factores humanos

En este trabajo, conductor principiante significa una persona con experiencia limitada en la conducción, independientemente de su edad. La adquisición de habilidades incluye aprender a coordinar aceleración, frenado y dirección, interpretar la señalización y anticipar situaciones cambiantes.

La NHTSA describe la falta de experiencia como uno de los factores relevantes en el riesgo de los conductores jóvenes [6]. Esa evidencia corresponde principalmente a población joven de Estados Unidos y no permite cuantificar por sí sola el riesgo de todos los principiantes de la CDMX. Sin embargo, sirve como antecedente para considerar las dificultades de aprendizaje y diseñar una interfaz de asistencia que no exija una interacción compleja.

| Factor de diseño | Posible dificultad durante el aprendizaje | Respuesta propuesta en el prototipo |
|---|---|---|
| Atención y percepción | Identificar tarde una señal mientras se atienden los mandos. | Detección mediante cámara RGB-D y aviso audible. |
| Anticipación | Valorar incorrectamente el espacio disponible antes de una intersección. | Predicción basada en distancia y conducta de aproximación. |
| Regulación de velocidad | Mantener una aceleración incompatible con un nuevo límite. | Limitador longitudinal PI. |
| Coordinación lateral | Desviarse del centro del carril, especialmente en curvas. | Control compartido de dirección basado en el mapa. |
| Comprensión de la asistencia | No saber si el sistema está activo o qué intervención realiza. | Cambio de modo por voz o botón y alertas de estado. |

Estas relaciones son hipótesis de diseño; no representan resultados de una evaluación psicológica de los participantes. La interfaz también puede introducir distracción, dependencia excesiva o confusión de modo, por lo que su utilidad requiere validación específica con usuarios.

## 5. Marco normativo y selección de escenarios

El Reglamento de Tránsito de la Ciudad de México establece las reglas de circulación que motivan los escenarios. El artículo 9 aborda los límites de velocidad y el artículo 10 las preferencias de paso en intersecciones. El texto oficial debe consultarse para conocer las condiciones y excepciones aplicables [7]. El circuito a escala reproduce situaciones representativas, no todos los requisitos del reglamento.

| Situación vial | Conducta que interesa prevenir | Implementación experimental |
|---|---|---|
| Alto | Continuar sin detenerse ante la señal. | Predicción de riesgo y reducción a cero de la orden de tracción; detención objetivo de 2 s. |
| Ceda el paso | Aproximación sin moderar la marcha o sin considerar la prioridad. | Reducción de tracción; no demuestra cesión efectiva ante otro usuario. |
| Glorieta | Aproximación inadecuada al acceso. | Reducción de velocidad; no evalúa conflictos reales con otros vehículos. |
| Semáforo rojo | Rebasar la línea de alto con luz roja. | Detección de color, predicción y solicitud de detención. |
| Límites de 20 y 50 km/h | Exceder la referencia señalizada. | Limitador PI con referencias adaptadas al vehículo a escala. |
| Permanencia en carril | Desviación lateral respecto a la trayectoria. | Corrección de dirección mediante Stanley modificado. |

La detención programada de dos segundos es un parámetro del prototipo, no una duración legal universal. Asimismo, el error lateral respecto a un mapa es una métrica de laboratorio; no equivale automáticamente a una infracción por invadir un carril reservado.

## 6. Justificación de un sistema ADAS activo

Detectar una señal no basta para prevenir un incumplimiento. La clase de objeto indica qué elemento se observa; la distancia, la velocidad y la acción del conductor ayudan a valorar cómo se aproxima el vehículo. El reto consiste en utilizar esta información para decidir una intervención adecuada y evitar actuar innecesariamente cuando la maniobra ya es correcta.

El proyecto integra cuatro etapas funcionales:

<div class="ctx-flow">
<div class="ctx-stage"><strong>01 · Percibir</strong>Reconocer señales, colores de semáforos, distancia y pose.</div>
<div class="ctx-stage"><strong>02 · Predecir</strong>Estimar riesgo de incumplimiento durante la aproximación.</div>
<div class="ctx-stage"><strong>03 · Intervenir</strong>Modificar tracción o dirección cuando corresponde.</div>
<div class="ctx-stage"><strong>04 · Comunicar</strong>Informar al conductor y registrar la respuesta.</div>
</div>

Los sistemas avanzados de asistencia pueden advertir o intervenir sobre funciones concretas. La clasificación SAE J3016 distingue la asistencia sostenida en un eje de movimiento (nivel 1) de la asistencia simultánea sostenida en los ejes lateral y longitudinal (nivel 2), manteniendo al conductor como supervisor. El proyecto toma el nivel 2 como referencia de diseño [8], no como certificación del prototipo. La mera presencia de alertas, frenado puntual o un modo llamado autónomo no demuestra un nivel SAE determinado.

La propuesta combina la identificación del entorno con modelos de predicción de infracciones, un controlador PI para limitar velocidad, un controlador lateral Stanley modificado y una interfaz de voz. Esta integración permite estudiar conjuntamente percepción, decisión, interacción y control físico. No se afirma que sea superior a todos los ADAS comerciales ni que las tecnologías individuales sean nuevas.

## 7. Planteamiento del problema

El problema de ingeniería consiste en transformar mediciones heterogéneas del vehículo y su entorno en acciones de asistencia oportunas. Una intervención tardía puede resultar insuficiente; una intervención injustificada puede alterar una maniobra correcta del conductor. Se necesita distinguir cuándo existe riesgo, seleccionar la acción correspondiente y coordinarla con el mando humano, considerando la incertidumbre de las mediciones, el procesamiento distribuido y la latencia.

### Pregunta de investigación

**¿Cómo desarrollar e integrar un sistema de asistencia activo, inspirado en la automatización parcial SAE nivel 2, que intervenga sobre la velocidad, las solicitudes de detención y la dirección para reducir incumplimientos viales asociados a la conducción con poca experiencia, y cómo evaluar su funcionamiento en un entorno urbano a escala?**

### Hipótesis de trabajo

En escenarios comparables del circuito experimental, la activación de un sistema de percepción, predicción y control compartido puede reducir la proporción de oportunidades en las que el vehículo incumple los criterios definidos de velocidad, detención y mantenimiento de carril, frente al modo manual. Esta hipótesis se refiere al prototipo y al protocolo de laboratorio; no presupone una reducción demostrada de accidentes ni un efecto poblacional.

## 8. Propuesta y relevancia del proyecto

Para estudiar el problema se emplea un Quanser QCar 1 a escala 1:10, conectado a MATLAB, Simulink y QUARC. La cámara RGB-D permite detectar elementos viales y estimar su distancia; la odometría y el mapa de grafos proporcionan referencias de movimiento. En la configuración final documentada, la asistencia lateral recibe directamente la pose de VICON y el EKF constituye una rama separada de estimación. Los modelos neuronales estiman el riesgo en señalamientos y semáforos, mientras los controladores y selectores del modo determinan las órdenes aplicadas al vehículo.

El circuito incluye señalización diseñada en CAD y cuatro semáforos programables mediante ESP32 y un panel Flask. El volante y los pedales permiten reproducir mandos humanos; la interacción por voz y las alertas audibles complementan el control. Este entorno ofrece una plataforma reproducible para estudiar las relaciones entre los distintos subsistemas antes de considerar su transferencia a vehículos de tamaño real.

## 9. Delimitación y alcance

| Dimensión | Alcance del proyecto |
|---|---|
| Geográfica | Situaciones inspiradas en la normativa vial de CDMX. |
| Física | Vehículo a escala y circuito interior instrumentado. |
| Funcional | Señales de alto, ceda, glorieta, límites 20/50, semáforo rojo y desviación lateral. |
| Humana | Pruebas con un conductor, sin una muestra representativa de principiantes. |
| Técnica | Sensores, procesamiento distribuido y control dentro de las condiciones de laboratorio. |
| Evaluación | Cumplimiento de criterios experimentales y comportamiento de los subsistemas. |
| Fuera de alcance | Tráfico mixto real, peatones reales, variaciones meteorológicas, homologación vehicular y evaluación de reducción de siniestros en vía pública. |

La escala geométrica no garantiza equivalencia dinámica con un automóvil real. El prototipo no está destinado a circular en vías públicas. Para estudiar una transferencia sería necesario validar la robustez de la percepción, la respuesta de actuadores, la seguridad funcional, la interacción humana y el desempeño en escenarios representativos, bajo condiciones de ensayo controladas.

## 10. Vinculación con la metodología

El contexto determina las situaciones que se deben reproducir, las variables que deben observarse y los criterios de éxito. La comparación entre modo manual y asistido permite evaluar si las intervenciones cambian el comportamiento bajo el protocolo definido. Para interpretar los resultados deben contabilizarse oportunidades de infracción, no solamente vueltas completas, y diferenciar las detecciones correctas de las intervenciones efectivas.

Los objetivos, el procedimiento experimental y los resultados se desarrollan en las páginas siguientes del reporte. Los algoritmos, el hardware y el código fuente se encuentran en la sección Documentación.

## Referencias

1. Organización Mundial de la Salud. (2023). [*Global status report on road safety 2023*](https://www.who.int/publications/i/item/9789240086517/).
2. Organización Mundial de la Salud. [*Road traffic injuries*](https://www.who.int/news-room/fact-sheets/detail/road-traffic-injuries/). Ficha informativa.
3. INEGI. [*Accidentes de Tránsito Terrestre en Zonas Urbanas y Suburbanas (ATUS)*](https://www.inegi.org.mx/programas/accidentes/). Programa estadístico y documentación metodológica.
4. Secretaría de Movilidad de la Ciudad de México. [*Preguntas frecuentes sobre Fotocívicas*](https://www.semovi.cdmx.gob.mx/tramites-y-servicios/vehiculos-particulares/fotocivicas/preguntas-frecuentes-sobre-fotocivicas).
5. Secretaría de Seguridad Ciudadana de la Ciudad de México. (2025). [*Infracciones Fotocívicas, enero–junio de 2025*](https://www.ssc.cdmx.gob.mx/storage/app/media/Transito/Actualizaciones/infracciones-fotocivicas-Jun-2025.pdf#page=7). Tabla de sanciones y motivos. Los porcentajes y la gráfica son cálculos propios.
6. National Highway Traffic Safety Administration. [*Countermeasures That Work: Young Drivers — Understanding the Problem*](https://www.nhtsa.gov/book/countermeasures-that-work/young-drivers/understanding-problem).
7. Consejería Jurídica y de Servicios Legales de la Ciudad de México. [*Reglamento de Tránsito de la Ciudad de México*](https://data.consejeria.cdmx.gob.mx/index.php/articulo-leyes-y-reglamentos/28-reglamentos/1029-reglamento-de-transito-del-distrito-federal). Portal oficial.
8. SAE International. (2021). [*J3016_202104: Taxonomy and Definitions for Terms Related to Driving Automation Systems for On-Road Motor Vehicles*](https://doi.org/10.4271/J3016_202104). Edición de referencia del proyecto; véase también la [clasificación SAE de nivel 2](https://saemobilus.sae.org/topics/electrical-electronics-and-avionics/automation/driving-automation/level-2-partial-driving-automation).
