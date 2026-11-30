---
layout: default
title: "Control longitudinal y lateral"
nav_order: 40
parent: "Documentación"
---

# Control longitudinal y lateral
## Integración de los subsistemas de control
<figure class="q-evidence"><a href="{{ '/assets/capturas/04-adas-final.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/04-adas-final.png' | relative_url }}" alt="Captura 04 · Integración longitudinal ADAS"></a><figcaption><strong>Captura 04 · Integración longitudinal ADAS.</strong> ADAS_RNA_senalamientos y ADAS_RNA_semaforos reciben matrix_detection, Vel y throttle. adas_throttle_rna arbitra las banderas y genera thr_rna; LimitadorVelocidad produce throttle_adas. El max combina la luz solicitada y la luz de intervención. Las funciones de empaquetado entregan edo_infra y alerta_semaforo. Seleccionar para ampliar.</figcaption></figure>

## Arbitraje de infracciones
`adas_throttle_rna` recibe banderas de las redes, velocidad, pedal y color del semáforo; activa una máquina de estados. Alto y rojo cortan la tracción, ceda y glorieta limitan el pedal y activan luz de paro. Un mando cero no equivale a medir fuerza de frenado. La detención efectiva depende del vehículo. La prioridad programada es alto, semáforo, ceda y glorieta. La intervención se dispara por flanco ascendente y se rearma cuando baja la bandera o vence el tiempo de salida. Estos son parámetros del archivo SLX, no mediciones de desempeño.

| Maniobra | Mando durante la intervención | Condición programada de salida |
|---|---|---|
| Alto | Tracción cero, luz de paro | 2 s detenido por debajo de 0.03 m/s; máximo 8 s |
| Semáforo | Tracción cero, luz de paro | Verde durante 0.2 s; máximo 15 s |
| Ceda | Pedal positivo limitado a 0.07, luz de paro | 2 s |
| Glorieta | Pedal positivo limitado a 0.07, luz de paro | 1.5 s |

El vencimiento de una espera no demuestra que sea seguro reanudar la marcha; es un comportamiento experimental que requiere revisión antes de extrapolar a un auto real.
## ISA · PI
El `LimitadorVelocidad` recibe la salida longitudinal previa y limita según la señal 20/50. Confianza ≥0.80 durante tres muestreos. Si cambia a un límite menor, aplica al confirmarlo; para aumentar, espera la distancia de aproximación estimada. El límite permanece hasta una nueva señal.

| Parámetro | Valor en SLX |
|---|---|
| VEL_MAX | 1.30 m/s |
| VEL_20 | 20/3.6/10 = 0.556 m/s |
| VEL_50 | 1.00 m/s (cap experimental, no 1.389) |
| Kp, Ki | 0.45, 0.12 |
| Margen | 0.035 m/s |
| Integral máx. | 1.0 |
| Throttle máx. | 0.20 |

`e = v_lim − margen − v`; se integra el error con Ts y se satura. `u_out = min(u_entrada,u_cap)` para tracción positiva; si e≤0 corta tracción. Se conserva la petición más restrictiva de la cadena y no se demanda acelerar por cuenta propia en modo asistido.

<figure><a href="{{ '/assets/adas-v2/isa.jpg' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/isa.jpg' | relative_url }}" alt="Controlador PI y gestión del límite, lámina 31"></a><figcaption>Controlador PI y gestión del límite, lámina 31 · Presentación final del proyecto. Seleccionar para ampliar.</figcaption></figure>

## Selección de modo y actuadores
La selección final se realiza en `IO with QCar`, mediante tres switches. La captura se encuentra en [Arquitectura]({{ '/docs/arquitectura.html' | relative_url }}). Un valor mayor que 0.5 selecciona ADAS; los modos 1 y 2 no se distinguen en este selector.

## Stanley modificado · asistencia de carril
El mapa permite elegir un nodo cerca del punto de control, 0.15 m por delante del centro. Candidatos a ≤0.30 m y diferencia angular ≤1.2 rad. Se considera giro del conductor y curvatura para elegir rama. El error lateral y angular se compensan con curvatura anticipada; la referencia lateral combina `atan(Lκ) − Kψeψ − atan(Klat·e_lat/(v+v0))`. L=0.256 m, Klat=1.5, Kψ=1, v0=0.30 m/s.

La pista mide 0.36 m de ancho y el QCar 0.21 m; la holgura central nominal es 0.075 m. El peso de intervención crece entre 0.03 y 0.075 m lejos de cruces; en cruces entre 0.10 y 0.20 m, con transición según d_cruce. `δ_mix=(1−w)δ_drv+wδ_c`. La función devuelve giro, estado, errores y peso. La pose de entrada en el modelo adjunto es VICON, no el EKF.

<figure><a href="{{ '/assets/adas-v2/stanley.jpg' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/stanley.jpg' | relative_url }}" alt="Asistencia lateral Stanley modificada, lámina 30"></a><figcaption>Asistencia lateral Stanley modificada, lámina 30 · Presentación final del proyecto. Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/capturas/05-adas-carril.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/05-adas-carril.png' | relative_url }}" alt="Captura 05 · Asistencia lateral"></a><figcaption><strong>Captura 05 · Asistencia lateral.</strong> adas_carril recibe steering, pose VICON agrupada, new_POSE, vel_count, marcha y MAPA_QCAR desde GRAFO2. Publica steering_adas, estado_asistencia_carril, e_lat, e_psi y peso. La pose conectada es VICON, no Pose_EKF. Seleccionar para ampliar.</figcaption></figure>

## Luces y modos
El adaptador `volante/MATLAB Function1` transforma ejes y botones en giro, throttle, marcha y luces; los switches seleccionan mandos manuales o ADAS. La evidencia de direccionales corresponde a accionamiento humano, no a detección automática de cambio de carril.

<figure><a href="{{ '/assets/adas-v2/direccionales.jpg' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/direccionales.jpg' | relative_url }}" alt="Accionamiento de luces desde volante, lámina 26"></a><figcaption>Accionamiento de luces desde volante, lámina 26 · Presentación final del proyecto. Seleccionar para ampliar.</figcaption></figure>

### Capturas de la interfaz física
<figure class="q-evidence"><a href="{{ '/assets/capturas/03-volante.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/03-volante.png' | relative_url }}" alt="Captura 03 · Interfaz del volante físico"></a><figcaption><strong>Captura 03 · Interfaz del volante físico.</strong> El subsistema volante recibe time_simulation y distribuye steering, throttle, cuatro direccionales, luz de freno, reversa, faros, marcha y modo_ctrl. Seleccionar para ampliar.</figcaption></figure>
<figure class="q-evidence"><a href="{{ '/assets/capturas/16-volante-interno.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/16-volante-interno.png' | relative_url }}" alt="Captura 16 · Adquisición y adaptación del mando"></a><figcaption><strong>Captura 16 · Adquisición y adaptación del mando.</strong> Host Initialize habilita el enlace de host; Host Game Controller obtiene ejes y botones. adaptador_qcar genera las señales de manejo e iluminación, mientras detectar_boton4 produce el evento de cambio de modo. El tiempo del modelo también entra al adaptador. Seleccionar para ampliar.</figcaption></figure>

### Prueba de direccionales
<div class="q-media"><video controls playsinline preload="none" poster="{{ '/assets/videos/direccionales.jpg' | relative_url }}" aria-label="Accionamiento de direccionales desde el volante"><source src="{{ '/assets/videos/direccionales.mp4' | relative_url }}" type="video/mp4">Tu navegador no admite el video HTML5.</video><p><strong>Accionamiento de direccionales desde el volante</strong> · 26.6 s, edición acelerada 2×. Se observa el mando humano y la iluminación del QCar; no se mide latencia con esta edición. <a href="{{ '/assets/videos/direccionales.mp4' | relative_url }}">Abrir MP4</a></p></div>
