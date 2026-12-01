---
layout: default
title: "Fusión de sensores en Simulink"
nav_order: 32
parent: "Documentación"
---

<style>
.mod-hero{background:linear-gradient(125deg,#173842,#28616b);color:#fff;padding:1.35rem 1.55rem;border-radius:12px;margin:1rem 0 1.5rem}.mod-hero h1{color:#fff!important;margin:.25rem 0 .5rem}.mod-hero p{color:#e5f1f2;margin:.25rem 0}.mod-eq{overflow-x:auto;border-left:3px solid #82a9ad;background:#f5f9fa;color:#173c44;padding:.55rem .8rem;margin:.9rem 0;border-radius:4px}.arch-note,.arch-warn{padding:.8rem 1rem;border-left:3px solid #82a9ad;background:#eef5f5;margin:1rem 0;color:#173c44}.arch-warn{border-color:#bd8752;background:#fff6e8}.mod-steps{display:grid;gap:.5rem;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));margin:1rem 0}.mod-steps div{border:1px solid #c7dadd;background:#f4f9f9;border-radius:8px;padding:.7rem}.mod-steps strong{display:block;color:#28616b}
</style>
<script>
window.MathJax = window.MathJax || {tex:{inlineMath:[['\\(','\\)']],displayMath:[['\\[','\\]']]},options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']}};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>

<div class="mod-hero"><p class="q-kicker" style="color:#b8e0df">DOCUMENTACIÓN TÉCNICA · QCAR 1</p><h1>Fusión de sensores en Simulink</h1><p>IMU, rueda, ICP, EKF con clones y comparación experimental contra VICON.</p></div>

## Localización y estimación

El proyecto desarrolla tres fuentes de trayectoria y una rama de fusión; VICON aporta una referencia externa y también se utiliza directamente en el control de carril. La odometría visual aparece en el SLX, pero está comentada. No se considera parte de la ruta activa.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/diagramas/localizacion.svg' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/diagramas/localizacion.svg' | relative_url }}" alt="Figura 7. Relación entre la odometría por rueda y giroscopio, ICP, EKF, VICON y el control lateral"></a><figcaption>Figura 7. Relación entre la odometría por rueda y giroscopio, ICP, EKF, VICON y el control lateral · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/10-pose-estimation.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/10-pose-estimation.png' | relative_url }}" alt="Figura 8. Subsistemas de estimación de pose; la rama Visual Odometry aparece deshabilitada"></a><figcaption>Figura 8. Subsistemas de estimación de pose; la rama Visual Odometry aparece deshabilitada · Seleccionar para ampliar.</figcaption></figure>

### IMU y odometría por encoder

El bloque HIL Read adquiere giroscopio, acelerómetro y magnetómetro. `corregir_imu` aplica el sesgo del giroscopio y la calibración del magnetómetro; `estimar_yaw` integra la componente angular `wz` con Ts fijo. La rama Wheel recibe las cuentas del encoder desenvueltas, `wz_IMU`, tiempo y reset. `odometria_encoder_gyro` convierte el incremento de cuentas a distancia usando 720 × 4 cuentas por revolución, relación de engranajes `(13×19)/(70×37)` y radio de rueda 0.033 m. La función estima el sesgo del gyro cuando detecta reposo y utiliza el tiempo medido entre muestras. La pose sigue la convención θ=0 hacia +Y, positivo a la izquierda.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/09-imu.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/09-imu.png' | relative_url }}" alt="Figura 9. Publicación de yaw_IMU y wz_IMU"></a><figcaption>Figura 9. Publicación de yaw_IMU y wz_IMU · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/17-imu-interno.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/17-imu-interno.png' | relative_url }}" alt="Figura 10. Corrección de mediciones e integración de yaw"></a><figcaption>Figura 10. Corrección de mediciones e integración de yaw · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/20-wheel-interno.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/20-wheel-interno.png' | relative_url }}" alt="Figura 11. Función de odometría por encoder y giroscopio"></a><figcaption>Figura 11. Función de odometría por encoder y giroscopio · Seleccionar para ampliar.</figcaption></figure>

En esta convención el avance planar de longitud ds se representa mediante `dx = -ds·sin(θ)` y `dy = ds·cos(θ)`. La integración considera el giro durante el intervalo. Las salidas `ds` y `dth` permiten observar el movimiento incremental.

Código: [corregir_imu (.m)]({{ '/assets/arquitectura/matlab/corregir_imu.m' | relative_url }}) · [estimar_yaw (.m)]({{ '/assets/arquitectura/matlab/estimar_yaw.m' | relative_url }}) · [odometria_encoder_gyro (.m)]({{ '/assets/arquitectura/matlab/odometria_encoder_gyro.m' | relative_url }}).

### LiDAR e ICP

`Ranging Sensor` adquiere 360 mediciones por escaneo. La MATLAB Function `fcn` serializa distancia, ángulo y calidad en tres arreglos float32; agrega una cabecera ASCII `LICP`, un número de secuencia y la cantidad de puntos. El tamaño total es 4332 bytes (12 + 3 × 360 × 4). Se transmite por TCP 18020 a `lidar_odometry.py`. El servidor filtra puntos, calcula correspondencias point-to-line y aplica una pérdida Huber para limitar la influencia de valores atípicos. Su salida relativa para el EKF contiene seis doubles: contador, secuencia ancla, secuencia actual, dx, dy y dtheta (TCP 18021). La pose acumulada se envía por 18000 al comparador.

<div class="arch-note">La salida new_scan proviene de Ranging Sensor, mientras seq_scan proviene del contador del paquete. La coincidencia temporal de ambas señales debe verificarse en ejecución; el código de fcn incrementa el contador en cada llamada.</div>

Código: [fcn (.m)]({{ '/assets/arquitectura/matlab/fcn.m' | relative_url }}) · [lidar_odometry.py]({{ '/assets/arquitectura/python/lidar_odometry.py' | relative_url }}). La función [guardaRef (.m)]({{ '/assets/arquitectura/matlab/guardaRef.m' | relative_url }}) permanece en una rama comentada.

### Referencia externa
Véase [Localización y mapa de la pista]({{ '/docs/localizacion-mapa.html' | relative_url }}).


### Filtro de Kalman extendido

`kalman pose` encapsula `ekf_fusion` v5. El filtro mantiene seis estados principales (x, y, θ, escala gyro, sesgo gyro, escala de avance) y 40 clones de pose; los clones vinculan el incremento ICP con las secuencias históricas correspondientes. La revisión diagnóstica activa `MODO=1`, `USAR_RUEDA=true`, aplica una puerta de aceptación χ² de 16.27 y usa actualización Joseph de la covarianza. En esta revisión se restringe la ganancia de corrección de los estados 3–6; la actualización ICP es conservadora en posición. No se debe describir como una estimación activa del sesgo del gyro mediante ICP: el comentario de revisión indica que está deshabilitada.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/13-ekf-externo.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/13-ekf-externo.png' | relative_url }}" alt="Figura 12. Interfaz externa del EKF"></a><figcaption>Figura 12. Interfaz externa del EKF · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/19-ekf-interno.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/19-ekf-interno.png' | relative_url }}" alt="Figura 13. Interior del EKF, salidas de diagnóstico y envío al comparador"></a><figcaption>Figura 13. Interior del EKF, salidas de diagnóstico y envío al comparador · Seleccionar para ampliar.</figcaption></figure>

<div class="arch-note"><strong>Decisión de implementación.</strong> La conexión de theta_wheel a yaw_imu_in está indicada explícitamente en el código de ekf_fusion: usa el giro integrado en odometría wheel con dt medido y corrección de sesgo en reposo, no la integración independiente yaw_IMU con Ts fijo. VICON no es una medición del EKF.</div>

| Parámetro | Valor guardado |
|---|---:|
| Clones | 40 |
| Ruido base ICP posición | 0.08 m |
| Ruido proporcional ICP posición | 0.03 m/m |
| Ruido ICP angular | 0.10 rad |
| Gate ICP | 16.27 |

Código: [ekf_fusion (.m)]({{ '/assets/arquitectura/matlab/ekf_fusion.m' | relative_url }}).

### Comparación de trayectorias

El comparador recibe poses de VICON, LiDAR, Wheel y EKF, alinea la comparación por tiempo de recepción y calcula errores respecto a la referencia VICON. No genera las odometrías. El Scope `theta comparison` permite comparar orientaciones, aunque la entrada de `theta_lidar` aparece sin fuente conectada en la captura y el XML. La salida de Wheel se publica por TCP 18003; la rama de envío VO por 18008 está comentada.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/11-comparacion-theta.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/11-comparacion-theta.png' | relative_url }}" alt="Figura 14. Scope de comparación angular"></a><figcaption>Figura 14. Scope de comparación angular · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/12-envio-poses.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/12-envio-poses.png' | relative_url }}" alt="Figura 15. Envío de poses; salida Wheel activa y rama VO deshabilitada"></a><figcaption>Figura 15. Envío de poses; salida Wheel activa y rama VO deshabilitada · Seleccionar para ampliar.</figcaption></figure>

Código: [comparar_odometrias.py]({{ '/assets/arquitectura/python/comparar_odometrias.py' | relative_url }}).

## Desarrollo matemático de la odometría
La distancia por cuenta del encoder es:

<div class="mod-eq">\[c_m=\frac{2\pi(0.033)}{720\cdot4}\frac{13\cdot19}{70\cdot37},\qquad \Delta s=c_m\Delta N\]</div>

En reposo (15 muestras con incremento de cuentas de magnitud como máximo 1) se anula el avance y el giro. Si el gyro permanece cerca de su sesgo, se actualiza con filtro exponencial de coeficiente 0.02. Fuera de reposo, el giro corregido se integra con el tiempo medido, con 1/30 s como respaldo.

<div class="mod-eq">\[\Delta\theta=k_g(\omega_z-b)\Delta t,\quad a=\theta_k+\Delta\theta/2\]</div>

<div class="mod-eq">\[x_{k+1}=x_k-\Delta s\sin a,\quad y_{k+1}=y_k+\Delta s\cos a,\quad\theta_{k+1}=\operatorname{wrap}(\theta_k+\Delta\theta)\]</div>

La integración en punto medio aproxima el movimiento curvo y mantiene la convención de +Y adelante. No confundir esta odometría de encoder y gyro con una medición directa de la dirección de las ruedas.

## ICP point-to-line robusto
Se filtran rangos 0.18–7 m, calidad mínima 0.05, puntos no finitos y voxeles de 0.045 m. El ángulo físico se convierte a XY con head0=90° y sentido +1. Las normales se estiman por PCA local (5 vecinos), descartando discontinuidades. El árbol cKDTree obtiene vecinos próximos; se restringe el movimiento a avance longitudinal s y giro θ:

<div class="mod-eq">\[t(s,\theta)=s[-\sin(\theta/2),\cos(\theta/2)]^T,\qquad r_i=n_i^T(R(\theta)a_i+t-b_i)\]</div>

<div class="mod-eq">\[\rho_\delta(r)=\begin{cases}r^2/2& |r|\leq\delta\\\delta(|r|-\delta/2)& |r|>\delta\end{cases}\]</div>

<div class="mod-eq">\[w_i=\min(1,\delta/\max(|r_i|,10^{-9})),\quad (J^TWJ+10^{-5}I)\Delta=-J^TWr\]</div>

| Parámetro | Valor |
|---|---:|
| Máximo de iteraciones | 22 |
| Distancia máxima de correspondencia | 0.30 m |
| Umbral Huber | 0.065 m |
| Pares mínimos antes de filtrar residuo | 45 |
| Fracción mínima de correspondencias | 0.25 |
| Escaneos perdidos antes de reanclar | 8 |

El algoritmo rechaza soluciones degeneradas (condición de H superior a 2×10⁶); limita el paso del optimizador y devuelve pose, RMSE de correspondencias y proporción de pares. El RMSE interno ICP no es el RMSE de trayectoria respecto a VICON. La restricción no holonómica evita traslación lateral independiente; puede perjudicar si hay deslizamiento o una orientación del sensor incorrecta.

## Formulación del EKF con clones
Se mantiene un estado de 6 componentes principales más 40 poses históricas de tres componentes (126 elementos). El movimiento de rueda y gyro predice el estado y la covarianza. Una formulación general de la actualización que implementa esta arquitectura es:

<div class="mod-eq">\[\hat x_k^-=f(\hat x_{k-1},u_k),\qquad P_k^-=F_kP_{k-1}F_k^T+Q_k\]</div>

<div class="mod-eq">\[\nu=z-h(\hat x^-),\quad S=HP^-H^T+R,\quad d^2=\nu^TS^{-1}\nu\]</div>

<div class="mod-eq">\[K=P^-H^TS^{-1},\quad \hat x^+=\hat x^-+K\nu,\quad P^+=(I-KH)P^-(I-KH)^T+KRK^T\]</div>

La observación es un movimiento relativo entre dos clones correspondientes a las secuencias del ICP; no una pose VICON. Si no se encuentra el clon o se supera d²=16.27, se rechaza la actualización. En MODO=1 se restringen filas de la ganancia de los estados 3–6; la ecuación anterior expresa el marco general, no implica que todos los estados reciban corrección. La forma Joseph conserva mejor la simetría y positividad numérica. Consultar `ekf_fusion.m` para el Jacobiano, convención y ajustes exactos.

## Evaluación respecto a VICON
Para poses asociadas por tiempo de recepción (tolerancia 0.15 s), el error posicional es la norma euclidiana de la diferencia de XY, con alineación según la configuración del comparador. MAE y RMSE agregan los errores válidos:

<div class="mod-eq">\[e_i=\sqrt{(x_i-x_i^{ref})^2+(y_i-y_i^{ref})^2},\qquad MAE=\frac1N\sum_i e_i,\qquad RMSE=\sqrt{\frac1N\sum_i e_i^2}\]</div>

No se dispone de los CSV de trayectorias para recalcular métricas. El comparador está configurado para evaluar posición sin heading, y la asociación por recepción no garantiza sincronización exacta de adquisición.

## Evidencia audiovisual
<div class="q-media"><video controls playsinline preload="none" poster="{{ '/assets/videos/cuatro-trayectorias.jpg' | relative_url }}" aria-label="Comparación de las cuatro trayectorias"><source src="{{ '/assets/videos/cuatro-trayectorias.mp4' | relative_url }}" type="video/mp4">Tu navegador no admite el video HTML5.</video><p><strong>Comparación de las cuatro trayectorias</strong> · 73.9 s. Visualización separada de VICON, LiDAR, Wheel y EKF durante un recorrido. <a href="{{ '/assets/videos/cuatro-trayectorias.mp4' | relative_url }}">Abrir MP4</a></p></div>
<div class="q-media"><video controls playsinline preload="none" poster="{{ '/assets/videos/trayectorias-superpuestas.jpg' | relative_url }}" aria-label="Trayectorias superpuestas y error respecto a VICON"><source src="{{ '/assets/videos/trayectorias-superpuestas.mp4' | relative_url }}" type="video/mp4">Tu navegador no admite el video HTML5.</video><p><strong>Trayectorias superpuestas y error respecto a VICON</strong> · 73.9 s. Superposición XY y métricas mostradas durante el recorrido; no se recalcularon los errores a partir de los videos. <a href="{{ '/assets/videos/trayectorias-superpuestas.mp4' | relative_url }}">Abrir MP4</a></p></div>

---
[Arquitectura general e inventario del SLX]({{ '/docs/arquitectura.html' | relative_url }}) · [Interfaces y código fuente]({{ '/docs/interfaces.html' | relative_url }})
