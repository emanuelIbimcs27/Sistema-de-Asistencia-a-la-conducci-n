---
layout: default
title: Documentación
nav_order: 2
has_children: true
permalink: /documentacion/
---
# Documentación técnica
<p class="q-kicker">Del sensor al actuador</p>
La documentación se organiza por subsistema y sigue las señales reales del archivo SLX final. Cada capítulo explica el propósito, las entradas/salidas, los algoritmos, sus dependencias y los criterios de verificación.

<figure><a href="{{ '/assets/adas-v2/arquitectura.jpg' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/arquitectura.jpg' | relative_url }}" alt="Arquitectura conceptual, lámina 25"></a><figcaption>Arquitectura conceptual, lámina 25 · Presentación final del proyecto. Seleccionar para ampliar.</figcaption></figure>

| Etapa | Contenido |
|---|---|
| Plataforma | Pista, QCar, señalización y semáforos |
| Adquisición y percepción | RGB-D, JPEG, ONNX y distancia |
| Localización | Encoder, IMU, LiDAR, VICON, mapa de grafos y EKF |
| Decisión | Redes de infracción y arbitraje |
| Control | PI longitudinal, Stanley lateral, luces y modos |
| Operación | TCP, scripts, datos, montaje, capturas y diagnóstico |

> La arquitectura conceptual y el cableado guardado no son idénticos: consulte la página de arquitectura y la auditoría de consistencia antes de presentar el resultado.

## Evidencia del montaje
La implementación está ilustrada con 20 capturas reales de Simulink y videos de pruebas. Consulta la [galería]({{ '/docs/capturas-simulink.html' | relative_url }}) para localizar cada imagen o sigue los capítulos de percepción, localización, control y voz.
