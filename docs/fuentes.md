---
layout: default
title: "Anexos y referencias"
nav_order: 90
parent: "Reporte"
permalink: /docs/fuentes.html
---

<style>
.rep-hero{background:#193b49;color:#fff;padding:1.4rem 1.6rem;border-radius:12px;margin:1rem 0 1.5rem}.rep-hero h1{color:#fff!important;margin:.15rem 0 .5rem}.rep-hero p{color:#e4edf0;margin:.3rem 0}.rep-kicker{font-size:.75rem;font-weight:700;letter-spacing:.11em;text-transform:uppercase}.rep-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.8rem;margin:1rem 0}.rep-card{border:1px solid #cedde0;border-radius:9px;padding:1rem;background:#f8fbfb;color:#233b44}.rep-card strong{display:block;font-size:1.45rem;color:#28616b}.rep-card p{margin:.3rem 0;font-size:.86rem}.rep-note{border-left:4px solid #28616b;padding:.7rem 1rem;background:#edf5f5;color:#203a43;margin:1rem 0}.rep-limit{border-left:4px solid #b14a54;padding:.7rem 1rem;background:#fbf0f1;color:#51353c;margin:1rem 0}.rep-bar{height:1.25rem;background:#e5ebee;border-radius:5px;overflow:hidden;margin:.3rem 0 .7rem}.rep-bar span{height:100%;display:block;background:#28616b}.rep-bar.a span{background:#b14a54}.rep-media video,.rep-media img{width:100%;height:auto;border-radius:8px}.rep-media{margin:1.2rem 0}.rep-media figcaption{font-size:.85rem;color:#536871}.rep-embed{aspect-ratio:16/9;width:100%}.rep-embed iframe{width:100%;height:100%;border:0;border-radius:8px}.rep-eq{overflow-x:auto;background:#f4f8f9;padding:.5rem .8rem;border-left:3px solid #82a9ad}.rep-links a{display:inline-block;margin:.2rem .35rem .2rem 0;padding:.35rem .65rem;border:1px solid #8aa8af;border-radius:5px;font-size:.85rem;text-decoration:none}.rep-table{overflow-x:auto}@media(max-width:650px){.rep-grid{grid-template-columns:1fr}}
</style>

<div class="rep-hero"><p class="rep-kicker">Proyecto terminal · QCar 1 · IBERO</p><h1>Anexos y referencias</h1><p>Biblioteca de recursos, documentación reproducible y fuentes científicas, normativas y técnicas.</p></div>

## 1. Identificación del proyecto y fuentes primarias

**Título:** Desarrollo de un sistema de asistencia a la conducción nivel 2 para la prevención de infracciones viales en conductores principiantes en CDMX.

**Autores:** Emanuel Iturbe Rebolledo y Diego Márquez Esqueda. Ingeniería Mecatrónica y Sistemas Ciberfísicos, Universidad Iberoamericana Ciudad de México. Asesores: Huber Girón Nieto y Julio Antonio Caballero Mora. Presentación final: 30 de noviembre de 2026.

El proyecto se documenta mediante materiales propios: modelo Simulink, funciones MATLAB, scripts Python, notebooks de entrenamiento, archivos CAD, firmwares, aplicación web de semáforos, imágenes del circuito, capturas de subsistemas y registros audiovisuales. Las referencias externas fundamentan las técnicas y el marco normativo; no sustituyen las evidencias propias ni constituyen acreditaciones de cumplimiento normativo.

<div class="rep-links"><a href="https://github.com/emanuelIbimcs27/Sistema-de-Asistencia-a-la-conducci-n">Repositorio de código y documentación</a><a href="https://drive.google.com/drive/folders/1qg7O7QODSx36XOUMc21Gq_52xBz2Oq1c">Carpeta de CSV de entrenamiento</a><a href="https://youtu.be/4b0sfSXmBo4">Demostración general</a></div>

El enlace de Drive fue proporcionado por el equipo; no se verificó su acceso o contenido durante esta revisión. El video se referencia como material cualitativo. La presentación final de 44 páginas se utiliza como fuente histórica del protocolo y resultados, no como imágenes insertadas en estas páginas.

## 2. Biblioteca de descargas

### 2.1 Modelo de Simulink, funciones y scripts

| Recurso | Descripción | Descarga |
|---|---|---|
| Modelo QCar1, revisión (6) | Modelo SLX de referencia de la arquitectura documentada. Requiere MATLAB, Simulink, QUARC y archivos externos. | [SLX]({{ '/assets/arquitectura/descargas/QCar1_hardware_deteciones4_v6.slx' | relative_url }}) |
| Biblioteca de código | Funciones extraídas del SLX, scripts asociados e inventario del código en la actualización de arquitectura. | [ZIP]({{ '/assets/arquitectura/descargas/codigo-arquitectura.zip' | relative_url }}) |
| Inventario de sistemas | Identificación y organización de subsistemas XML. | [CSV]({{ '/assets/arquitectura/inventario/sistemas.csv' | relative_url }}) |
| Inventario de bloques | Identificadores, tipos y atributos de bloques. | [CSV]({{ '/assets/arquitectura/inventario/bloques.csv' | relative_url }}) |
| Inventario de conexiones | Ramas de origen y destino. | [CSV]({{ '/assets/arquitectura/inventario/conexiones.csv' | relative_url }}) |
| Inventario de funciones | Nombres y ubicación de las funciones extraídas. | [CSV]({{ '/assets/arquitectura/inventario/funciones.csv' | relative_url }}) |

Las funciones extraídas se publican para estudio, trazabilidad y reutilización. Algunas fueron diseñadas para ejecución dentro de MATLAB Function y dependen de constantes, estados persistentes, `coder.load`, tipos de datos o parámetros del modelo. Descargar un `.m` no implica que sea un programa autónomo listo para ejecutar.

### 2.2 Índice de funciones MATLAB principales

| Función | Propósito | Archivo |
|---|---|---|
| `adaptador_qcar` | Volante, pedales, luces y marcha | [MATLAB]({{ '/assets/arquitectura/matlab/adaptador_qcar.m' | relative_url }}) |
| `detectar_boton4` | Detección de botón | [MATLAB]({{ '/assets/arquitectura/matlab/detectar_boton4.m' | relative_url }}) |
| `addDepth` | Estimación de distancia RGB-D | [MATLAB]({{ '/assets/arquitectura/matlab/addDepth.m' | relative_url }}) |
| `corregir_imu` | Corrección de mediciones inerciales | [MATLAB]({{ '/assets/arquitectura/matlab/corregir_imu.m' | relative_url }}) |
| `estimar_yaw` | Orientación angular | [MATLAB]({{ '/assets/arquitectura/matlab/estimar_yaw.m' | relative_url }}) |
| `odometria_encoder_gyro` | Odometría wheel/gyro | [MATLAB]({{ '/assets/arquitectura/matlab/odometria_encoder_gyro.m' | relative_url }}) |
| `fcn` | Serialización LiDAR | [MATLAB]({{ '/assets/arquitectura/matlab/fcn.m' | relative_url }}) |
| `ekf_fusion` | EKF con clones | [MATLAB]({{ '/assets/arquitectura/matlab/ekf_fusion.m' | relative_url }}) |
| `ADAS_RNA_senalamientos` | Predicción de señales | [MATLAB]({{ '/assets/arquitectura/matlab/ADAS_RNA_senalamientos.m' | relative_url }}) |
| `ADAS_RNA_semaforos` | Predicción de semáforos | [MATLAB]({{ '/assets/arquitectura/matlab/ADAS_RNA_semaforos.m' | relative_url }}) |
| `adas_throttle_rna` | Gestor longitudinal | [MATLAB]({{ '/assets/arquitectura/matlab/adas_throttle_rna.m' | relative_url }}) |
| `limitador_velocidad_adas_qcar1` | Limitador PI | [MATLAB]({{ '/assets/arquitectura/matlab/limitador_velocidad_adas_qcar1.m' | relative_url }}) |
| `adas_carril` | Control lateral | [MATLAB]({{ '/assets/arquitectura/matlab/adas_carril.m' | relative_url }}) |
| `GestorModoManejo` | Gestión del modo | [MATLAB]({{ '/assets/arquitectura/matlab/GestorModoManejo.m' | relative_url }}) |
| `contar_pulsos` | Conteo de pulsos | [MATLAB]({{ '/assets/arquitectura/matlab/contar_pulsos.m' | relative_url }}) |
| `empaquetar_estado_rna` | Empaquetado de estados | [MATLAB]({{ '/assets/arquitectura/matlab/empaquetar_estado_rna.m' | relative_url }}) |
| `alerta_semaforo_voz` | Estados de alerta de semáforos | [MATLAB]({{ '/assets/arquitectura/matlab/alerta_semaforo_voz.m' | relative_url }}) |
| `cargar_mapa_qcar` | Carga de mapa de nodos y aristas | [MATLAB]({{ '/assets/arquitectura/matlab/cargar_mapa_qcar.m' | relative_url }}) |
| `exportar_vuelta_csv` | Exportación MAT a CSV | [MATLAB]({{ '/assets/arquitectura/matlab/exportar_vuelta_csv.m' | relative_url }}) |

Para las demás funciones y las ramas de desarrollo, consultar el inventario completo. La presencia de una función en el ZIP no implica que su rama esté activa en el SLX.

### 2.3 Programas Python

| Programa | Responsabilidad | Archivo |
|---|---|---|
| `servidor_qcar_best2_jpeg.py` | Inferencia visual ONNX y respuesta TCP | [Python]({{ '/assets/arquitectura/python/servidor_qcar_best2_jpeg.py' | relative_url }}) |
| `lidar_odometry.py` | ICP point-to-line y Huber | [Python]({{ '/assets/arquitectura/python/lidar_odometry.py' | relative_url }}) |
| `comparar_odometrias.py` | Visualización y comparación contra VICON | [Python]({{ '/assets/arquitectura/python/comparar_odometrias.py' | relative_url }}) |
| `vicon.py` | Adquisición de pose óptica | [Python]({{ '/assets/arquitectura/python/vicon.py' | relative_url }}) |
| `qcar_map2.py` | Construcción del mapa dirigido | [Python]({{ '/assets/arquitectura/python/qcar_map2.py' | relative_url }}) |
| `alertas_qcar_tcp.py` | Recepción de estados y reproducción de audios | [Python]({{ '/assets/arquitectura/python/alertas_qcar_tcp.py' | relative_url }}) |
| `asistente_voz_simulink2.py` | Reconocimiento de voz, botón y control de modo | [Python]({{ '/assets/arquitectura/python/asistente_voz_simulink2.py' | relative_url }}) |

### 2.4 Notebooks y datos de entrenamiento

| Notebook | Contenido | Descarga |
|---|---|---|
| Detección visual | Preparación de datos, YOLOv8, evaluación y exportación ONNX. | [IPYNB]({{ '/assets/modulos/notebooks/deteccion-yolov8.ipynb' | relative_url }}) |
| Predictor de señalamientos | Pasadas, etiquetas, selección de características, entrenamiento y comparación. | [IPYNB]({{ '/assets/modulos/notebooks/predictor-senalamientos.ipynb' | relative_url }}) |
| Predictor de semáforos | Variables absolutas/relativas y validación por pasada. | [IPYNB]({{ '/assets/modulos/notebooks/predictor-semaforos.ipynb' | relative_url }}) |

Los notebooks contienen salidas guardadas. Las imágenes, CSV y pesos utilizados en el entrenamiento no se incluyen necesariamente dentro de cada notebook. Es necesario disponer de sus datasets y dependencias, y verificar que las credenciales de Roboflow o servicios externos no estén expuestas. Los resultados guardados no garantizan una ejecución idéntica con versiones distintas de librerías.

### 2.5 Diseño mecánico y semáforos inteligentes

| Recurso | Contenido | Descarga |
|---|---|---|
| Biblioteca CAD | Seis IPT y cinco GLB de piezas de señalización/semáforos. | [ZIP CAD]({{ '/assets/pista/descargas/modelos-cad.zip' | relative_url }}) |
| Proyecto Flask y ESP32 | Aplicación web, plantilla, CSS, configuración, dependencias y cuatro firmwares. | [ZIP proyecto]({{ '/assets/pista/descargas/control-semaforos.zip' | relative_url }}) |
| Servidor Flask | `app.py`, comunicación HTTP y ejecución de secuencias. | [Python]({{ '/assets/pista/descargas/app.py' | relative_url }}) |
| Configuración | Direcciones IP de los dispositivos. | [JSON]({{ '/assets/pista/descargas/devices.json' | relative_url }}) |
| Dependencias | Flask y requests. | [TXT]({{ '/assets/pista/descargas/requirements.txt' | relative_url }}) |
| Semáforo 1 | Firmware con su pinout particular. | [Arduino]({{ '/assets/pista/firmware/Semaforo1/Semaforo1.ino' | relative_url }}) |
| Semáforo 2 | Firmware con su pinout particular. | [Arduino]({{ '/assets/pista/firmware/Semaforo2/Semaforo2.ino' | relative_url }}) |
| Semáforo 3 | Firmware con su pinout particular. | [Arduino]({{ '/assets/pista/firmware/Semaforo3/Semaforo3.ino' | relative_url }}) |
| Semáforo 4 | Firmware con su pinout particular. | [Arduino]({{ '/assets/pista/firmware/Semaforo4/Semaforo4.ino' | relative_url }}) |

Los modelos editables se conservan en IPT y las exportaciones GLB se utilizan para inspección web. El firmware público usa marcadores para credenciales Wi-Fi. El control HTTP del panel es infraestructura de laboratorio; no debe publicarse como servicio accesible desde Internet ni utilizarse para controlar señales de tránsito reales. Para instrucciones y visores individuales, consultar [Plataforma y pista]({{ '/docs/pista.html' | relative_url }}).

### 2.6 Evidencias audiovisuales y gráficas

| Recurso | Acceso |
|---|---|
| Demostración integrada | [YouTube](https://youtu.be/4b0sfSXmBo4) |
| Direccionales | [MP4]({{ '/assets/videos/direccionales.mp4' | relative_url }}) |
| Detección visual | [MP4]({{ '/assets/videos/deteccion-senales.mp4' | relative_url }}) |
| Cuatro trayectorias | [MP4]({{ '/assets/videos/cuatro-trayectorias.mp4' | relative_url }}) |
| Trayectorias superpuestas | [MP4]({{ '/assets/videos/trayectorias-superpuestas.mp4' | relative_url }}) |
| Recorrido original | [MP4]({{ '/assets/videos/recorrido-original.mp4' | relative_url }}) |
| Capturas Simulink | [Galería de 20 capturas]({{ '/docs/capturas-simulink.html' | relative_url }}) |
| Gráficas de entrenamiento | [Datos y entrenamiento]({{ '/docs/datos-y-deteccion.html' | relative_url }}) |

## 3. Manifiesto de reproducción experimental

| Dependencia | Estado y uso |
|---|---|
| MATLAB / Simulink / QUARC | Requieren instalación compatible, licencias y acceso al QCar de primera generación. |
| Python y librerías | ONNX Runtime GPU, NumPy, SciPy, OpenCV, Matplotlib y dependencias de audio/voz según cada script. |
| CUDA y cuDNN | Compatibilidad con el proveedor de inferencia de ONNX Runtime. |
| VICON Tracker y DataStream SDK | Configuración del objeto, calibración y acceso al servidor de captura. |
| ONNX de detección | `qcar_v2_roundcdmx_best_2.onnx`, requerido por el servidor; binario no incluido en los recursos revisados. |
| Pesos predictor semáforos | `modelo_semaforos.mat`, requerido por `coder.load`; no incluido en los recursos revisados. |
| Mapa final de pista | `qcar_map_nodos.csv`, `qcar_map_edges.csv` y JSON; generables con VICON y script de mapeo, archivos finales no inspeccionados. |
| Audios y generación | Los scripts de reproducción/voz están disponibles; los MP3 finales y generador original no se proporcionaron en el paquete revisado. |
| CSV de entrenamiento | Enlace Drive externo; falta confirmar estructura y disponibilidad. |
| MAT de evaluación A/B/C | Necesarios para recalcular tasas, exclusiones, tiempos y métricas; no inspeccionados en esta revisión. |
| Código servidor VO | No disponible; la rama visual está deshabilitada en el SLX final inspeccionado. |

Antes de una reproducción, registrar versiones de software, fecha, configuración, semillas de entrenamiento, hashes de archivos, mapa de clases, parámetros de control y procedencia de los datos. No almacenar tokens API ni contraseñas en el repositorio. Si se publica código de terceros, respetar su licencia y atribución; no asumir una licencia abierta para los materiales del proyecto si todavía no ha sido definida.

## 4. Trazabilidad de fuentes y capítulos

| Área | Fuente primaria de evidencia | Referencia conceptual |
|---|---|---|
| Problemática vial | Informe de SSC e investigación del equipo | OMS, Reglamento y SEMOVI |
| Nivel de asistencia | SLX, control y pruebas físicas | SAE J3016, NHTSA |
| Percepción | Notebook YOLO, servidor y capturas | Ultralytics, ONNX Runtime |
| Localización | Scripts ICP/VICON, EKF y videos | Censi, MathWorks, VICON |
| Control | Funciones PI y Stanley extraídas | Thrun, Mulder y teoría de control |
| Predicción | Notebooks y funciones MATLAB | Validación agrupada, Adam, métricas |
| Voz | Scripts, pruebas reportadas | Whisper y Groq |
| Infraestructura | CAD, ESP32 y aplicación Flask | Quanser, documentación técnica de plataformas |
| Resultados | Informe del 30/11/2026 y salidas de notebooks | Definiciones de métricas y protocolo |

## 5. Referencias bibliográficas y técnicas

Se conserva la numeración de las 26 referencias del marco teórico para facilitar la trazabilidad. Se añaden fuentes complementarias que documentan herramientas, algoritmos y procedimientos, sin afirmar que se haya consultado cada versión exacta durante el desarrollo original. Las páginas legales deben consultarse en su edición vigente para aplicaciones fuera del laboratorio. Los vínculos no comprobados individualmente pueden cambiar.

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

### 5.1 Fuentes complementarias sobre seguridad vial y automatización

27. INEGI (2023). [Censo Nacional de Seguridad Pública Estatal 2023, presentación de resultados](https://www.inegi.org.mx/contenidos/programas/cnspe/2023/doc/cnspe_2023_resultados.pdf). Fuente nacional de contexto, no de eficacia del prototipo.
28. SEDATU (2024). [NOM-004-SEDATU-2023, Estructura y diseño para vías urbanas](https://sidof.segob.gob.mx/notas/docFuente/5723137). Referencia de infraestructura vial.
29. SEMOVI (2024). [Manual de Dispositivos para el Control del Tránsito de la Ciudad de México](https://semovi.cdmx.gob.mx/storage/app/media/Manuales/2024/MDCT_.pdf). Contexto para señalización física.
30. NHTSA. [Automated Vehicle Safety](https://www.nhtsa.gov/vehicle-safety/automated-vehicle-safety). Distinción entre automatización y asistencia.
31. ISO y SAE (2021). [ISO/SAE PAS 22736:2021](https://www.iso.org/standard/73766.html). Taxonomía de automatización; una intervención puntual no acredita por sí sola un nivel.

### 5.2 Fuentes complementarias de percepción y localización

32. MathWorks. [Bicycle Kinematic Model](https://www.mathworks.com/help/robotics/ref/bicyclekinematicmodel.html). Referencia del modelo cinemático.
33. MathWorks. [matchScans](https://www.mathworks.com/help/nav/ref/matchscans.html). Referencia de registro de escaneos; el ICP del equipo está implementado en Python.
34. Open3D. [Robust kernels](https://www.open3d.org/docs/latest/tutorial/t_pipelines/t_robust_kernel.html). Referencia conceptual sobre pérdidas robustas, no dependencia del script.
35. Huber, P. J. (1964). Robust Estimation of a Location Parameter. *Annals of Mathematical Statistics*, 35(1), 73–101. [DOI: 10.1214/aoms/1177703732](https://doi.org/10.1214/aoms/1177703732).
36. Censi, A. (2008). An ICP variant using a point-to-line metric. [DOI: 10.1109/ROBOT.2008.4543181](https://doi.org/10.1109/ROBOT.2008.4543181). Identificador de la referencia 16.
37. Intel RealSense. [Documentación técnica de RealSense](https://dev.realsenseai.com/). Adquisición de imágenes y profundidad.
38. MathWorks. [PID Controller](https://www.mathworks.com/help/simulink/slref/pidcontroller.html). Referencia conceptual de control y saturación; el PI del equipo se implementa mediante MATLAB Function.

### 5.3 Herramientas de implementación y documentación

39. Python Software Foundation. [socket](https://docs.python.org/3/library/socket.html) y [struct](https://docs.python.org/3/library/struct.html). Comunicación y serialización.
40. SciPy. [cKDTree](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.cKDTree.html). Búsqueda de vecinos en el ICP.
41. NumPy. [Documentación](https://numpy.org/doc/). Procesamiento de arreglos y álgebra numérica.
42. OpenCV. [Documentación](https://docs.opencv.org/). Procesamiento visual.
43. Espressif. [Arduino ESP32](https://docs.espressif.com/projects/arduino-esp32/en/latest/). GPIO, red y entorno embebido.
44. Pallets. [Flask](https://flask.palletsprojects.com/). Servidor de la interfaz de semáforos.
45. Requests. [Documentación](https://requests.readthedocs.io/). Peticiones HTTP del servidor.
46. Autodesk. [Inventor Help](https://help.autodesk.com/view/INVNTOR/2026/ENU/). Diseño CAD editable.
47. Khronos Group. [glTF](https://www.khronos.org/gltf/). Formato de intercambio 3D.
48. Google. [model-viewer](https://modelviewer.dev/). Visualización de GLB en el navegador.
49. Just the Docs. [Documentación del tema](https://just-the-docs.com/). Organización y navegación del reporte.
50. GitHub. [GitHub Pages](https://docs.github.com/en/pages). Publicación mediante integración continua.

## 6. Criterios de uso de las fuentes

Las métricas propias se citan con su unidad de análisis (frame, pasada, oportunidad o intento), conjunto de evaluación y versión cuando esté disponible. Las fuentes normativas contextualizan las maniobras y el diseño, sin homologar el prototipo. Las referencias de herramientas explican su funcionamiento; no prueban que se usaron todas sus funciones. Las comparaciones entre versiones de documentos deben resolverse mediante los archivos fuente y un registro de cambios, no sustituyendo retrospectivamente los resultados.

Para el desarrollo de las ecuaciones, consultar [Marco teórico]({{ '/docs/fundamentos.html' | relative_url }}). Para la ruta experimental, [Objetivos y metodología]({{ '/docs/metodologia.html' | relative_url }}). Para discrepancias y pendientes, [Consistencia y alcance técnico]({{ '/docs/auditoria.html' | relative_url }}).
