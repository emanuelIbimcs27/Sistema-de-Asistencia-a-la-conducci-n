---
layout: default
title: "Galería de capturas de Simulink"
nav_order: 70
parent: "Documentación"
---

<style>
.mod-hero{background:linear-gradient(125deg,#173842,#28616b);color:#fff;padding:1.35rem 1.55rem;border-radius:12px;margin:1rem 0 1.5rem}.mod-hero h1{color:#fff!important;margin:.25rem 0 .5rem}.mod-hero p{color:#e5f1f2;margin:.25rem 0}.mod-eq{overflow-x:auto;border-left:3px solid #82a9ad;background:#f5f9fa;color:#173c44;padding:.55rem .8rem;margin:.9rem 0;border-radius:4px}.arch-note,.arch-warn{padding:.8rem 1rem;border-left:3px solid #82a9ad;background:#eef5f5;margin:1rem 0;color:#173c44}.arch-warn{border-color:#bd8752;background:#fff6e8}.mod-steps{display:grid;gap:.5rem;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));margin:1rem 0}.mod-steps div{border:1px solid #c7dadd;background:#f4f9f9;border-radius:8px;padding:.7rem}.mod-steps strong{display:block;color:#28616b}
</style>
<script>
window.MathJax = window.MathJax || {tex:{inlineMath:[['\\(','\\)']],displayMath:[['\\[','\\]']]},options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']}};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>

<div class="mod-hero"><p class="q-kicker" style="color:#b8e0df">DOCUMENTACIÓN TÉCNICA · QCAR 1</p><h1>Galería de capturas de Simulink</h1><p>Inventario de veinte capturas reales, enlaces a módulos y ampliación individual.</p></div>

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

## Galería ampliable
<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/01-rgb-depth.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/01-rgb-depth.png' | relative_url }}" alt="01 rgb depth"></a><figcaption>01 rgb depth · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/02-deteccion-distancia.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/02-deteccion-distancia.png' | relative_url }}" alt="02 deteccion distancia"></a><figcaption>02 deteccion distancia · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/03-volante.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/03-volante.png' | relative_url }}" alt="03 volante"></a><figcaption>03 volante · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/04-adas-final.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/04-adas-final.png' | relative_url }}" alt="04 adas final"></a><figcaption>04 adas final · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/05-adas-carril.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/05-adas-carril.png' | relative_url }}" alt="05 adas carril"></a><figcaption>05 adas carril · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/06-registro-semaforos.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/06-registro-semaforos.png' | relative_url }}" alt="06 registro semaforos"></a><figcaption>06 registro semaforos · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/07-registro-validacion.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/07-registro-validacion.png' | relative_url }}" alt="07 registro validacion"></a><figcaption>07 registro validacion · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/08-asistente-conductor.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/08-asistente-conductor.png' | relative_url }}" alt="08 asistente conductor"></a><figcaption>08 asistente conductor · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/09-imu.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/09-imu.png' | relative_url }}" alt="09 imu"></a><figcaption>09 imu · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/10-pose-estimation.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/10-pose-estimation.png' | relative_url }}" alt="10 pose estimation"></a><figcaption>10 pose estimation · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/11-comparacion-theta.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/11-comparacion-theta.png' | relative_url }}" alt="11 comparacion theta"></a><figcaption>11 comparacion theta · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/12-envio-poses.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/12-envio-poses.png' | relative_url }}" alt="12 envio poses"></a><figcaption>12 envio poses · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/13-ekf-externo.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/13-ekf-externo.png' | relative_url }}" alt="13 ekf externo"></a><figcaption>13 ekf externo · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/14-tiempo.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/14-tiempo.png' | relative_url }}" alt="14 tiempo"></a><figcaption>14 tiempo · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/15-qcar-io.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/15-qcar-io.png' | relative_url }}" alt="15 qcar io"></a><figcaption>15 qcar io · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/16-volante-interno.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/16-volante-interno.png' | relative_url }}" alt="16 volante interno"></a><figcaption>16 volante interno · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/17-imu-interno.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/17-imu-interno.png' | relative_url }}" alt="17 imu interno"></a><figcaption>17 imu interno · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/18-voz-tcp.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/18-voz-tcp.png' | relative_url }}" alt="18 voz tcp"></a><figcaption>18 voz tcp · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/19-ekf-interno.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/19-ekf-interno.png' | relative_url }}" alt="19 ekf interno"></a><figcaption>19 ekf interno · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/20-wheel-interno.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/20-wheel-interno.png' | relative_url }}" alt="20 wheel interno"></a><figcaption>20 wheel interno · Seleccionar para ampliar.</figcaption></figure>

Las capturas proceden del modelo de la etapa anterior; el análisis del SLX v6 permite identificar diferencias y ramas comentadas.

---
[Arquitectura general e inventario del SLX]({{ '/docs/arquitectura.html' | relative_url }}) · [Interfaces y código fuente]({{ '/docs/interfaces.html' | relative_url }})
