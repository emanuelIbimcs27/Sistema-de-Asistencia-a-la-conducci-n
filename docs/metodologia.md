---
layout: default
title: "Objetivos y metodología"
nav_order: 5
parent: "Reporte"
---

# Objetivos y metodología

El objetivo general fue desarrollar una asistencia que actúe sobre el frenado, la velocidad, la dirección y las luces de freno del QCar 1 para prevenir infracciones en los escenarios seleccionados.

| Fase | Trabajo realizado | Evidencia |
|---|---|---|
| Análisis | Revisar asistencias existentes y seleccionar situaciones del reglamento de la CDMX. | Escenarios de velocidad, prioridad de paso, semáforo y carril. |
| Requerimientos | Relacionar cada necesidad con variables observables y criterios de desempeño. | Anticipación, calidad de detección y predicción, error de pose e intervenciones. |
| Diseño e integración | Construir la pista, adquirir vueltas y conectar percepción, localización, control y voz. | Modelo Simulink, servicios Python, notebooks y mapa con nodos orientados. |
| Validación | Calibrar sensores, definir reglas del juez y comparar vueltas con tres condiciones de conducción. | Conteos de infracciones, resultados de modelos y pruebas de reconocimiento de voz. |

## De la necesidad a la prueba

| Necesidad | Objetivo de diseño de la presentación | Qué se mide |
|---|---|---|
| Reconocer una señal a tiempo | Anticipación ≥ 0.5 s y mAP50 ≥ 0.90 | Distancia/velocidad durante la aproximación y detecciones contra anotaciones. |
| Predecir infracciones | F1 ≥ 0.90 | Etiquetas y predicciones con su unidad de evaluación, por pasada o por clase. |
| Intervenir a tiempo | Percepción a actuación ≤ 200 ms | Tiempo entre adquirir la observación y producir la orden. |
| Mantener el carril | RMSE de posición ≤ 5 cm a escala y cero cruces de línea central | Error frente a VICON y eventos en los tramos definidos. |
| Reducir intervenciones erróneas e infracciones | Falsas u omitidas ≤ 5 % y reducción global ≥ 50 % | Conteos con denominador explícito en los escenarios A, B y C. |

Estos umbrales proceden de la lámina 20. Los resultados disponibles se presentan en el capítulo de evaluación. El tiempo de inferencia de una imagen por sí solo cubre únicamente una parte de la latencia de extremo a extremo.
