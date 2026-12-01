<div align="center">

# Sistema de asistencia a la conducción — ADAS QCar 1

**Desarrollo de un sistema de asistencia a la conducción nivel 2 para la prevención de infracciones viales en conductores principiantes en CDMX**

Proyecto terminal · Ingeniería Mecatrónica y Sistemas Ciberfísicos  
Universidad Iberoamericana, Ciudad de México · 2026

![Plataforma](https://img.shields.io/badge/Plataforma-Quanser%20QCar%201-28616b)
![Control](https://img.shields.io/badge/Control-MATLAB%20%2F%20Simulink-0076a8)
![Procesamiento](https://img.shields.io/badge/Procesamiento-Python-3776ab)
![Visión](https://img.shields.io/badge/Visi%C3%B3n-YOLOv8%20%2F%20ONNX-28616b)
![Alcance](https://img.shields.io/badge/Alcance-Prototipo%20experimental-b3283d)

**[Documentación web](https://emanuelibimcs27.github.io/Sistema-de-Asistencia-a-la-conducci-n/)** · **[Video del sistema completo](https://youtu.be/4b0sfSXmBo4)** · **[Resultados](docs/evaluacion.md)** · **[Código y recursos](docs/fuentes.md)**

<img src="assets/pista/qcar/qcar-en-pista.jpg" alt="QCar 1 durante las pruebas físicas del proyecto" width="740">

*Plataforma vehicular utilizada durante las pruebas experimentales del proyecto.*

</div>

## Descripción del proyecto

La conducción urbana exige reconocer señales, anticipar situaciones de riesgo, mantener una velocidad apropiada y controlar la trayectoria del vehículo de manera simultánea. En conductores con poca experiencia, estas tareas pueden resultar particularmente demandantes debido a la necesidad de distribuir la atención y tomar decisiones oportunas.

Este proyecto desarrolla un prototipo de sistema avanzado de asistencia a la conducción (ADAS), orientado a la automatización parcial de nivel 2 de SAE J3016. Su propósito es investigar cómo integrar percepción artificial, estimación de estado, predicción del comportamiento, control automático e interacción humana para prevenir incumplimientos viales en un entorno experimental urbano a escala.

El prototipo se implementó sobre el **Quanser QCar 1**, utilizando un volante y pedales como interfaz del conductor, MATLAB/Simulink y QUARC para la adquisición y el control, servicios Python para el procesamiento especializado y una pista instrumentada con señalización diseñada en CAD y semáforos configurables mediante ESP32.

El conductor conserva la responsabilidad de supervisar el sistema. El proyecto no constituye una certificación SAE ni una validación para circular en vías públicas.

## ¿Qué busca demostrar este repositorio?

El repositorio reúne la investigación, las decisiones de ingeniería, el diseño, el código fuente y las evidencias experimentales del proyecto terminal. Su finalidad es documentar cómo se desarrolló un sistema ciberfísico completo, desde la identificación de una problemática vial hasta la implementación de algoritmos que modifican los mandos del vehículo físico.

Los objetivos técnicos son:

1. Detectar y clasificar señalamientos viales y semáforos mediante visión artificial, estimando su distancia al vehículo.
2. Estudiar y comparar métodos de localización mediante encoder, IMU, LiDAR y fusión de sensores, con VICON como referencia externa.
3. Representar la geometría de los carriles y bifurcaciones mediante un mapa de grafos dirigido.
4. Estimar el riesgo de infracción a partir de las mediciones del entorno y la conducta observada del conductor.
5. Intervenir sobre la tracción y la dirección mediante un limitador PI y un controlador Stanley modificado, conservando una estrategia de control compartido.
6. Integrar el cambio de modo por voz o botón y la generación de alertas audibles y luminosas.
7. Evaluar el sistema mediante pruebas físicas comparativas y documentar sus resultados, límites y posibilidades de mejora.

## Funciones de asistencia desarrolladas

| Situación experimental | Respuesta del prototipo |
| --- | --- |
| Alto | Solicitud de detención mediante corte de tracción y activación de luces de paro. |
| Ceda el paso | Restricción de la tracción durante la aproximación. |
| Glorieta | Reducción de velocidad mediante limitación del mando longitudinal. |
| Semáforo rojo | Intervención longitudinal ante el riesgo de cruce en rojo. |
| Límite de 20 km/h | Ajuste de la referencia de velocidad equivalente a escala. |
| Límite de 50 km/h | Actualización de la referencia del limitador inteligente de velocidad. |
| Desviación de carril | Corrección progresiva de la dirección a partir de la pose y el mapa. |
| Interacción con el conductor | Cambio de modo, alertas audibles e indicadores luminosos. |

Las condiciones de ceda el paso y glorieta se evalúan mediante criterios de velocidad en laboratorio; no representan una validación de la prioridad de paso frente a tráfico real. El corte de tracción tampoco equivale a un sistema de frenado de emergencia automotriz certificado.

## Arquitectura del sistema

El sistema integra cuatro etapas principales: adquisición de información, interpretación y estimación, decisión y control, y actuación física. Los servicios externos intercambian información con Simulink mediante TCP/IP.

```mermaid
flowchart TD
    CAM[Camara RGB-D] --> DET[YOLOv8 / ONNX]
    DET --> DEP[Estimacion de distancia]
    DEP --> RNA[Predictores de infraccion]
    PED[Volante y pedales] --> RNA
    RNA --> MAN[Gestor de maniobras]
    MAN --> PI[Limitador PI de velocidad]
    DEP --> PI
    VIC[VICON] --> LAT[Stanley modificado]
    MAP[Mapa dirigido de carriles] --> LAT
    PED --> LAT
    PED --> SEL[Arbitraje manual / ADAS]
    VOZ[Voz y boton] --> SEL
    PI --> SEL
    LAT --> SEL
    SEL --> IO[Interfaz fisica QCar]
    ENC[Encoder y giroscopio] --> EKF[EKF]
    LID[LiDAR / ICP robusto] --> EKF
    EKF --> EVAL[Comparacion de trayectorias]
    VIC --> EVAL
    MAN --> ALERT[Alertas audibles y luces]
    IO --> REG[Registro experimental]
```

*Esquema funcional simplificado. En la revisión (6) del SLX, la asistencia lateral recibe directamente la pose de VICON; el EKF permanece en una rama de estimación y comparación. El diagrama no sustituye el cableado detallado del modelo.*

[Consultar arquitectura completa de Simulink](docs/arquitectura.md) · [Ver diagrama técnico SVG](assets/arquitectura/diagramas/arquitectura-general.svg)

## Subsistemas y tecnologías

| Subsistema | Desarrollo y herramientas |
| --- | --- |
| Plataforma física | Quanser QCar 1, Jetson TX2, cámara RealSense RGB-D, LiDAR 2D, IMU, encoder, motor y servodirección. |
| Control e integración | MATLAB, Simulink, QUARC y funciones MATLAB incrustadas. |
| Percepción | YOLOv8, Roboflow, Google Colab, OpenCV, ONNX Runtime y CUDA; matriz de detección con información de profundidad. |
| Localización | Odometría encoder/giroscopio, ICP point-to-line con pérdida Huber, EKF con clones de pose y referencia VICON. |
| Representación de la pista | Mapeo de trayectorias mediante VICON, grafos dirigidos, CSV y JSON. |
| Predicción | Ingeniería de características, redes neuronales multicapa, comparación con Random Forest y validación agrupada por pasada. |
| Control longitudinal | Priorización de maniobras y limitador PI con saturaciones y restricciones del pedal. |
| Control lateral | Stanley modificado, compensación de curvatura, errores lateral y angular y mezcla progresiva del mando humano. |
| Interacción | Whisper mediante Groq, interpretación de comandos, botón del volante y reproducción de alertas. |
| Infraestructura experimental | Autodesk Inventor, modelos IPT/GLB, cuatro ESP32 con firmware Arduino y panel Flask para secuencias de semáforos. |
| Comunicación y evaluación | TCP/IP, HTTP, JSON, Host Disk, registros MAT/CSV y visualización de trayectorias. |

## Pista y entorno experimental

<img src="assets/pista/pista-anotada.png" alt="Circuito experimental con alto, ceda, glorieta, limites de velocidad y semaforos" width="740">

La pista reproduce un entorno urbano controlado a escala 1:10. Incluye un alto, dos señales de ceda el paso, una glorieta, límites de 20 y 50 km/h y cuatro semáforos. Los elementos fueron modelados en CAD y el panel web de control permite configurar estados y secuencias independientes en los cuatro ESP32 conectados a la red local.

El sistema de semáforos forma parte de la infraestructura de pruebas y no transmite directamente al ADAS el estado de las luces: el detector visual debe reconocerlo mediante la cámara.

[Plataforma, modelos CAD y semáforos](docs/pista.md)

## Validación y resultados

Se planteó un protocolo experimental de 50 vueltas, distribuido en tres condiciones:

| Caso | Vueltas | Condición |
| --- | ---: | --- |
| A | 20 | Infracciones intencionales sin intervención del ADAS. |
| B | 20 | Infracciones intencionales con el ADAS activo. |
| C | 10 | Conducción respetando las reglas con el ADAS activo. |

### Resultados destacados

| Indicador | Resultado reportado |
| --- | --- |
| Detector YOLOv8, mAP50 en test del notebook | 98.5 % |
| Predictor de señalamientos, F1 por pasada en test | 91.3 % |
| Predictor de señalamientos, F1 por pasada en validación cruzada | 86.5 % |
| Predictor de semáforos, F1 macro por pasada en validación cruzada | 78.9 % |
| Infracciones de alto, A → B | 20/20 → 0/16 oportunidades válidas |
| Cruces en rojo, A → B | 20/20 → 3/20 oportunidades válidas |
| Intervenciones innecesarias reportadas | 1/50 oportunidades (2 %) |

Las cifras de entrenamiento proceden de las salidas guardadas de los notebooks; las cifras de pista proceden de los resultados reportados por el equipo. Los denominadores del escenario de alto son distintos y requieren conservar las exclusiones al interpretar la comparación. No se extrapolan estos resultados a toda la población de conductores principiantes. La regla de referencia del predictor de semáforos obtuvo un F1 macro superior al de la red relativa seleccionada; esta diferencia se discute en el reporte.

[Consultar resultados, métricas y limitaciones](docs/evaluacion.md) · [Ver todas las evidencias](docs/evidencias.md)

## Demostración audiovisual

[![Ver demostración completa del sistema ADAS](https://img.youtube.com/vi/4b0sfSXmBo4/hqdefault.jpg)](https://youtu.be/4b0sfSXmBo4)

El video principal muestra la demostración integrada del prototipo. En la documentación web también se encuentran las pruebas de direccionales, detección de señalamientos, comparación de cuatro trayectorias, trayectorias superpuestas y el registro original de percepción.

## Navegación por la documentación

La página de GitHub Pages organiza el contenido en dos ramas complementarias: documentación de ingeniería y reporte académico.

| Documentación técnica | Reporte académico |
| --- | --- |
| [Plataforma y pista](docs/pista.md) | [Contexto y problemática](docs/contexto.md) |
| [Arquitectura en Simulink](docs/arquitectura.md) | [Objetivos y metodología](docs/metodologia.md) |
| [Percepción por cámara](docs/percepcion.md) | [Marco teórico](docs/fundamentos.md) |
| [Localización y mapa de la pista](docs/localizacion-mapa.md) | [Pruebas, resultados y límites](docs/evaluacion.md) |
| [Fusión de sensores](docs/localizacion.md) | [Demostración y evidencias](docs/evidencias.md) |
| [Copiloto y alertas audibles](docs/voz-alertas.md) | [Consistencia y alcance técnico](docs/auditoria.md) |
| [Control longitudinal y lateral](docs/control.md) | [Anexos y referencias](docs/fuentes.md) |
| [Datos y entrenamiento](docs/datos-y-deteccion.md) | |
| [Predicción en señalamientos](docs/predictor-senales.md) | |
| [Predicción en semáforos](docs/predictor-semaforos.md) | |
| [Interfaces TCP/IP y scripts](docs/interfaces.md) | |
| [Puesta en marcha y diagnóstico](docs/montaje.md) | |
| [Galería de capturas de Simulink](docs/capturas-simulink.md) | |

Para visualizar correctamente ecuaciones, visores 3D, videos y recursos con rutas Liquid, se recomienda consultar el **[sitio publicado](https://emanuelibimcs27.github.io/Sistema-de-Asistencia-a-la-conducci-n/)**.

## Código fuente y recursos reproducibles

| Recurso | Acceso |
| --- | --- |
| Modelo Simulink de referencia | [Descargar SLX](assets/arquitectura/descargas/QCar1_hardware_deteciones4_v6.slx) |
| Biblioteca MATLAB y Python | [Descargar ZIP](assets/arquitectura/descargas/codigo-arquitectura.zip) |
| Notebook de detección YOLOv8 | [IPYNB](assets/modulos/notebooks/deteccion-yolov8.ipynb) |
| Notebook de predicción de señalamientos | [IPYNB](assets/modulos/notebooks/predictor-senalamientos.ipynb) |
| Notebook de predicción de semáforos | [IPYNB](assets/modulos/notebooks/predictor-semaforos.ipynb) |
| Biblioteca CAD | [IPT y GLB](assets/pista/descargas/modelos-cad.zip) |
| Panel de semáforos y firmwares | [Flask y Arduino](assets/pista/descargas/control-semaforos.zip) |
| Datos de entrenamiento | [Carpeta de CSV en Google Drive](https://drive.google.com/drive/folders/1qg7O7QODSx36XOUMc21Gq_52xBz2Oq1c) |

Los archivos externos de pesos ONNX/MAT, datasets, mapas y audios necesarios para determinadas funciones deben verificarse antes de ejecutar el modelo. La disponibilidad y los permisos de la carpeta de Drive dependen de su propietario. Las credenciales y claves API deben configurarse localmente; no deben almacenarse en un repositorio público.

## Estructura del repositorio

```text
.
├── README.md                  # Presentación del proyecto
├── index.md                   # Portada del sitio web
├── manual.md                  # Entrada a documentación técnica
├── reporte.md                 # Entrada al reporte académico
├── docs/                      # Capítulos de investigación e implementación
├── assets/
│   ├── pista/                 # CAD, renders, semáforos y plataforma
│   ├── arquitectura/          # SLX, código, diagramas e inventarios
│   ├── modulos/               # Notebooks y gráficas
│   ├── capturas/              # Evidencias de Simulink
│   └── videos/                # Demostraciones experimentales
├── _sass/custom/              # Personalización visual
├── _config.yml                # Configuración Jekyll
├── Gemfile                    # Dependencias del sitio
└── .github/workflows/         # Publicación en GitHub Pages
```

## Reproducción y puesta en marcha

### Prototipo físico

El modelo requiere la plataforma Quanser QCar 1, MATLAB, Simulink, QUARC, una instalación de VICON para las funciones que utilizan su pose, una estación de trabajo con las dependencias Python correspondientes y una red local configurada. Para la inferencia visual se requiere el modelo ONNX correspondiente y un entorno CUDA compatible con el servidor publicado. Las funciones de voz necesitan las dependencias de audio y credenciales de Groq cuando corresponda.

Antes de ejecutar, consultar [Puesta en marcha y diagnóstico](docs/montaje.md) e [Interfaces TCP/IP](docs/interfaces.md). La puesta en marcha requiere calibración, validación de señales y verificación de la disponibilidad de los archivos auxiliares; no existe una instalación única que garantice la operación del sistema físico sin dichos pasos.

### Documentación web

Para consultar el reporte no es necesario disponer del QCar. El sitio utiliza Jekyll y Just the Docs y se publica mediante GitHub Actions.

Para editarlo localmente, con Ruby 3.3 y Bundler instalados:

```bash
git clone https://github.com/emanuelIbimcs27/Sistema-de-Asistencia-a-la-conducci-n.git
cd Sistema-de-Asistencia-a-la-conducci-n
bundle install
bundle exec jekyll serve
```

Abrir la dirección local que indique Jekyll. Para publicar cambios, mantener **Settings → Pages → Source → GitHub Actions** y utilizar el workflow `Deploy Jekyll site to Pages` del repositorio.

## Alcance y trabajo futuro

El proyecto demuestra la integración experimental de subsistemas de asistencia en un vehículo a escala, no la seguridad de un sistema automotriz comercial. La validación se realizó en un entorno controlado con un conductor; no incluye tráfico mixto, peatones reales ni todas las condiciones ambientales de CDMX. Algunas ramas estudiadas, como la odometría visual, permanecen deshabilitadas en el modelo de referencia.

Entre las líneas de continuación se encuentran evaluar el EKF como entrada del control lateral, ampliar el número de participantes y sesiones, mejorar la robustez del predictor de semáforos, validar los tiempos de respuesta extremo a extremo y reducir errores en el reconocimiento de comandos de voz.

Las discrepancias entre versiones y los requisitos de validación pendientes se encuentran en [Consistencia y alcance técnico](docs/auditoria.md).

## Autores y asesores

| Participación | Nombre |
| --- | --- |
| Autor | Emanuel Iturbe Rebolledo |
| Autor | Diego Márquez Esqueda |
| Asesor | Huber Girón Nieto |
| Asesor | Julio Antonio Caballero Mora |

**Ingeniería Mecatrónica y Sistemas Ciberfísicos**  
Universidad Iberoamericana, Ciudad de México  
Presentación final: 30 de noviembre de 2026.

## Referencias y atribución

La bibliografía científica, normativa y técnica se reúne en [Anexos y referencias](docs/fuentes.md). Este repositorio documenta un proyecto académico; las bibliotecas, plataformas y recursos de terceros conservan sus respectivas licencias y condiciones de uso.

---

<div align="center">
<strong>Percepción · Localización · Predicción · Control · Interacción humana</strong>
<br>
<a href="https://emanuelibimcs27.github.io/Sistema-de-Asistencia-a-la-conducci-n/">Consultar documentación completa del proyecto</a>
</div>
