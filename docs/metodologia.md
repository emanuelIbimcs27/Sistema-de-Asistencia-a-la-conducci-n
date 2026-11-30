---
layout: default
title: "Objetivos y metodología"
nav_order: 5
parent: "Reporte"
---

# Objetivos y metodología
## Objetivo general
Desarrollar un sistema de asistencia orientado al nivel 2 que controle frenado, velocidad, dirección y luces de freno para prevenir infracciones viales en conductores principiantes.
## Objetivos específicos
1. Analizar ADAS existentes e infracciones relevantes de CDMX.
2. Diseñar la arquitectura de hardware y software.
3. Desarrollar e integrar el sistema en Quanser QCar 1.
4. Evaluar el desempeño en un testbed urbano a escala.
## Justificación
El método Real–Ganar–Vale la pena de la presentación analiza la necesidad de asistencia a conductores nuevos, la diferenciación frente a ADAS centrados en alertas y el valor de evaluar la intervención con sensores de laboratorio antes de escalar. La prevención de infracciones constituye una hipótesis de beneficio; la reducción de siniestros no fue medida.
## Fases
| Fase | Actividades | Evidencia |
|---|---|---|
| 1. Análisis | Estudio de ADAS, reglamento y priorización | Matriz de escenarios E1–E6 |
| 2. Requerimientos | Usuario, RF/RNF, métricas | Tabla de criterios |
| 3. Diseño | Testbed, hardware/software, subsistemas, integración | SLX, scripts, pista y modelos |
| 4. Validación | Calibración, pruebas A/B/C, análisis | Registros, métricas y videos |
## Requerimientos y trazabilidad
| ID | Requerimiento | Verificación |
|---|---|---|
| RF1 | Detectar señal y semáforo | mAP50, recall, distancia |
| RF2 | Estimar pose y velocidad | RMSE contra VICON |
| RF3 | Predecir infracción | F1 por pasada |
| RF4 | Limitar tracción o detener | Eventos y tiempo de respuesta |
| RF5 | Corregir dirección | Error lateral y cruces |
| RF6 | Avisos de voz y luces | Pruebas de transición |
| RF7 | Cambio de modo por voz/botón | Exactitud y latencia |
| RNF1–3 | Control del conductor, falsas intervenciones, recuperación | Comparativas y pruebas de enlace |
## Objetivos cuantitativos (lámina 20)
| Métrica | Meta |
|---|---|
| mAP50 detector | ≥ 0.90 |
| F1 predictor | ≥ 0.90 |
| Latencia percepción-actuación | ≤ 200 ms |
| Error de pose | ≤ 0.05 m RMSE en pista |
| Cruces de línea central | 0 |
| Falsas/omitidas | ≤ 5% |
| Reducción de infracciones | ≥ 50% |
La meta no equivale a un resultado. La anticipación de una detección y la latencia extremo a extremo se evalúan por separado.
## Cronograma

<figure><a href="{{ '/assets/adas-v2/cronograma.jpg' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/cronograma.jpg' | relative_url }}" alt="Cronograma del proyecto, lámina 13"></a><figcaption>Cronograma del proyecto, lámina 13 · Presentación final del proyecto. Seleccionar para ampliar.</figcaption></figure>
