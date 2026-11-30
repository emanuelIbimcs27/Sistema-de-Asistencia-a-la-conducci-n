---
layout: default
title: "Galería de capturas de Simulink"
nav_order: 70
parent: "Documentación"
---

# Galería de capturas del modelo
<p class="q-kicker">20 capturas reales · Simulink / QUARC</p>
Las imágenes aportadas por el equipo se incluyen sin recrear el contenido. Selecciona una imagen para abrirla a tamaño completo. Cada captura está explicada en la sección técnica correspondiente. No hace falta fotografiar por separado cada Gain, Mux, Constant o Switch.

## Inventario
| N.º | Captura | Página de explicación |
|---:|---|---|
| 01 | [Adquisición RGB-D]({{ '/assets/capturas/01-rgb-depth.png' | relative_url }}) | [Ver subsistema]({{ '/docs/percepcion.html' | relative_url }}) |
| 02 | [Detección y distancia]({{ '/assets/capturas/02-deteccion-distancia.png' | relative_url }}) | [Ver subsistema]({{ '/docs/percepcion.html' | relative_url }}) |
| 03 | [Interfaz del volante físico]({{ '/assets/capturas/03-volante.png' | relative_url }}) | [Ver subsistema]({{ '/docs/control.html' | relative_url }}) |
| 04 | [Integración longitudinal ADAS]({{ '/assets/capturas/04-adas-final.png' | relative_url }}) | [Ver subsistema]({{ '/docs/control.html' | relative_url }}) |
| 05 | [Asistencia lateral]({{ '/assets/capturas/05-adas-carril.png' | relative_url }}) | [Ver subsistema]({{ '/docs/control.html' | relative_url }}) |
| 06 | [Registro dedicado a semáforos]({{ '/assets/capturas/06-registro-semaforos.png' | relative_url }}) | [Ver subsistema]({{ '/docs/evaluacion.html' | relative_url }}) |
| 07 | [Registro general de validación]({{ '/assets/capturas/07-registro-validacion.png' | relative_url }}) | [Ver subsistema]({{ '/docs/evaluacion.html' | relative_url }}) |
| 08 | [Asistente del conductor]({{ '/assets/capturas/08-asistente-conductor.png' | relative_url }}) | [Ver subsistema]({{ '/docs/voz-alertas.html' | relative_url }}) |
| 09 | [Salidas del subsistema IMU]({{ '/assets/capturas/09-imu.png' | relative_url }}) | [Ver subsistema]({{ '/docs/localizacion.html' | relative_url }}) |
| 10 | [Ramas de estimación de pose]({{ '/assets/capturas/10-pose-estimation.png' | relative_url }}) | [Ver subsistema]({{ '/docs/localizacion.html' | relative_url }}) |
| 11 | [Comparación angular]({{ '/assets/capturas/11-comparacion-theta.png' | relative_url }}) | [Ver subsistema]({{ '/docs/localizacion.html' | relative_url }}) |
| 12 | [Transmisión de poses]({{ '/assets/capturas/12-envio-poses.png' | relative_url }}) | [Ver subsistema]({{ '/docs/localizacion.html' | relative_url }}) |
| 13 | [Interfaz del estimador EKF]({{ '/assets/capturas/13-ekf-externo.png' | relative_url }}) | [Ver subsistema]({{ '/docs/localizacion.html' | relative_url }}) |
| 14 | [Base temporal del modelo]({{ '/assets/capturas/14-tiempo.png' | relative_url }}) | [Ver subsistema]({{ '/docs/arquitectura.html' | relative_url }}) |
| 15 | [Arbitraje y actuadores QCar]({{ '/assets/capturas/15-qcar-io.png' | relative_url }}) | [Ver subsistema]({{ '/docs/arquitectura.html' | relative_url }}) |
| 16 | [Adquisición y adaptación del mando]({{ '/assets/capturas/16-volante-interno.png' | relative_url }}) | [Ver subsistema]({{ '/docs/control.html' | relative_url }}) |
| 17 | [Adquisición y calibración inercial]({{ '/assets/capturas/17-imu-interno.png' | relative_url }}) | [Ver subsistema]({{ '/docs/localizacion.html' | relative_url }}) |
| 18 | [Comunicación del modo de manejo]({{ '/assets/capturas/18-voz-tcp.png' | relative_url }}) | [Ver subsistema]({{ '/docs/voz-alertas.html' | relative_url }}) |
| 19 | [Función EKF y salida TCP]({{ '/assets/capturas/19-ekf-interno.png' | relative_url }}) | [Ver subsistema]({{ '/docs/localizacion.html' | relative_url }}) |
| 20 | [Odometría encoder–giroscopio]({{ '/assets/capturas/20-wheel-interno.png' | relative_url }}) | [Ver subsistema]({{ '/docs/localizacion.html' | relative_url }}) |

## Capturas complementarias recomendadas

- Una panorámica de nivel superior del modelo entero, con las regiones principales y las etiquetas legibles.
- Interior de OBJECT DETECTION (compresión JPEG, clientes 18006/18007 y Reshape).
- Interior de LIDAR Odometry y VICON Odometry (empaquetado y conexión TCP).
- Interior de alertas_voz (formato de seis estados).
- Parámetros del bloque de cámara y ejemplo de detección con distancia válida.
- Scopes o gráficas de pruebas con valores visibles: velocidad real vs límite y error lateral.

No se requiere una captura de cada función MATLAB: las entradas/salidas, diagramas de flujo y fragmentos de código pueden ser más claros que fotografiar el editor. Exporta PNG de alta resolución sin datos sensibles.
