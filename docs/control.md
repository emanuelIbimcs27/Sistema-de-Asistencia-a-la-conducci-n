---
layout: default
title: "Control longitudinal y lateral"
nav_order: 40
parent: "Documentación"
---

<style>
.mod-hero{background:linear-gradient(125deg,#173842,#28616b);color:#fff;padding:1.35rem 1.55rem;border-radius:12px;margin:1rem 0 1.5rem}.mod-hero h1{color:#fff!important;margin:.25rem 0 .5rem}.mod-hero p{color:#e5f1f2;margin:.25rem 0}.mod-eq{overflow-x:auto;border-left:3px solid #82a9ad;background:#f5f9fa;color:#173c44;padding:.55rem .8rem;margin:.9rem 0;border-radius:4px}.arch-note,.arch-warn{padding:.8rem 1rem;border-left:3px solid #82a9ad;background:#eef5f5;margin:1rem 0;color:#173c44}.arch-warn{border-color:#bd8752;background:#fff6e8}.mod-steps{display:grid;gap:.5rem;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));margin:1rem 0}.mod-steps div{border:1px solid #c7dadd;background:#f4f9f9;border-radius:8px;padding:.7rem}.mod-steps strong{display:block;color:#28616b}
</style>
<script>
window.MathJax = window.MathJax || {tex:{inlineMath:[['\\(','\\)']],displayMath:[['\\[','\\]']]},options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']}};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>

<div class="mod-hero"><p class="q-kicker" style="color:#b8e0df">DOCUMENTACIÓN TÉCNICA · QCAR 1</p><h1>Control longitudinal y lateral</h1><p>Desarrollo matemático del PI, Stanley modificado, autoridad compartida y actuadores.</p></div>

## Interfaz del conductor

El subsistema `volante` contiene `Host Initialize`, `Host Game Controller`, `adaptador_qcar` y `detectar_boton4`. Convierte las señales del controlador de juego en órdenes de giro, acelerador, luces, marcha y modo. El adaptador aplica zona muerta de 0.03, inversión configurable, saturación de giro de ±0.5 rad y tracción de ±0.20. La marcha se selecciona con botones, y las direccionales parpadean con periodo de 0.7 s.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/03-volante.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/03-volante.png' | relative_url }}" alt="Figura 3. Señales publicadas por el volante físico"></a><figcaption>Figura 3. Señales publicadas por el volante físico · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/16-volante-interno.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/16-volante-interno.png' | relative_url }}" alt="Figura 4. Interior del subsistema de adquisición y adaptación del mando"></a><figcaption>Figura 4. Interior del subsistema de adquisición y adaptación del mando · Seleccionar para ampliar.</figcaption></figure>

| Botón | Acción definida en adaptador_qcar |
|---|---|
| 1 | Apagar indicadores |
| 2 | Faros |
| 4 | Solicitud de cambio de modo (función separada) |
| 5 / 6 | Direccionales izquierda / derecha |
| 7 / 8 | Reversa / avance |
| 9 | Intermitentes |

Funciones: [adaptador_qcar (.m)]({{ '/assets/arquitectura/matlab/adaptador_qcar.m' | relative_url }}) · [detectar_boton4 (.m)]({{ '/assets/arquitectura/matlab/detectar_boton4.m' | relative_url }}).

## Predicción y control longitudinal

El control longitudinal está compuesto por dos predictores, un gestor de maniobras y el limitador PI en cascada. Las RNA estiman riesgo; no accionan directamente el motor. El gestor resuelve prioridades y el PI limita la petición resultante. Se conservan los estados y señales que sirven para diagnóstico y alertas.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/diagramas/control-longitudinal.svg' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/diagramas/control-longitudinal.svg' | relative_url }}" alt="Figura 16. Cadena longitudinal y arbitraje final"></a><figcaption>Figura 16. Cadena longitudinal y arbitraje final · Seleccionar para ampliar.</figcaption></figure>

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/04-adas-final.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/04-adas-final.png' | relative_url }}" alt="Figura 17. ADAS FINAL: predictores, gestor de maniobras, limitador y estados"></a><figcaption>Figura 17. ADAS FINAL: predictores, gestor de maniobras, limitador y estados · Seleccionar para ampliar.</figcaption></figure>

### Gestor de maniobras

`adas_throttle_rna` recibe las banderas de los predictores, velocidad, pedal y color del semáforo. Los flancos de activación inician una maniobra, con prioridad alto > semáforo > ceda > glorieta. El estado de salida codifica libre (0), intervención (2) y salida (3). El modo identifica el tipo de maniobra: 1 alto, 2 ceda, 3 glorieta, 4 semáforo.

| Maniobra | Orden programada | Salida / límite |
|---|---|---|
| Alto | Tracción cero, luz de paro | 2 s bajo 0.03 m/s; máximo total 8 s |
| Semáforo | Tracción cero, luz de paro | Verde durante 0.2 s o máximo 15 s |
| Ceda | Tracción limitada a 0.07 y luz de paro | 2 s |
| Glorieta | Tracción limitada a 0.07 y luz de paro | 1.5 s |

<div class="arch-warn">Estos tiempos son condiciones programadas del prototipo de laboratorio, no garantías de detención ni reglas de circulación aplicables a un vehículo real. La tracción cero no equivale a frenado activo; la luz de paro es una salida de señalización.</div>

Código: [adas_throttle_rna (.m)]({{ '/assets/arquitectura/matlab/adas_throttle_rna.m' | relative_url }}).

### Limitador PI de velocidad

El subsistema `LimitadorVelocidad` implementa la función `limitador_velocidad_adas_qcar1`. Su finalidad es prevenir el exceso de velocidad mediante un **límite dinámico de tracción**, no mantener una velocidad de crucero. La entrada `thr_rna` ya contiene las restricciones del gestor de alto, semáforo, ceda y glorieta; el PI solo puede reducir una solicitud positiva, de modo que no anula una orden de detenerse. El lazo se cierra con la velocidad medida por el encoder (`Vel`, en m/s), que retorna desde `basicQCarIO1` a través de la conversión de velocidad.

#### Entradas, salidas y memoria del controlador

| Señal | Significado |
|---|---|
| `throttle_entrada` | Tracción solicitada después del gestor de maniobras (`thr_rna`) |
| `Vel` | Velocidad medida, en m/s |
| `det` | Matriz 7 × 10; filas 1, 2 y 7: clase, confianza y distancia en metros |
| `modo_final`, `reset` | Selección de asistencia y reinicio del estado persistente |
| `throttle_out` | Tracción limitada que se publica como `throttle_adas` |
| `limite_kmh`, `v_lim_mps` | Límite nominal reconocido y referencia efectiva del vehículo a escala |
| `estado` | 0: sin señal; 1: límite 20; 2: límite 50; 3: manual |

Las variables persistentes conservan el límite, el candidato, el número de confirmaciones, la integral y el límite pendiente con su distancia restante. Por ello, perder de vista una señal no elimina automáticamente el límite vigente. La entrada `reset` existe, pero no tiene conexión explícita en la raíz guardada.

#### 1. Reconocimiento y confirmación del límite

En cada iteración se busca entre las diez columnas la detección de clase 4 o 5 con mayor confianza, siempre que sea al menos 0.80. Si no hay una detección elegible, el contador se reinicia; si cambia la clase, el contador empieza en uno. La confirmación requiere tres iteraciones consecutivas con la misma clase. Con un paso nominal de 1/30 s esto equivale a tres muestras del modelo (0.10 s de periodo acumulado), **no necesariamente tres imágenes independientes**.

<div class="mod-eq">\[j^*=\underset{j:\,c_j\in\{4,5\},\;p_j\geq0.80}{\operatorname{arg\,max}}\;p_j\]</div>

Aquí, <span class="arch-math">\(c_j\)</span> es el ID, <span class="arch-math">\(p_j\)</span> la confianza y <span class="arch-math">\(j^*\)</span> la columna elegida. La clase 4 corresponde a 20 km/h y la 5 a 50 km/h según las constantes de la función. Un primer límite o uno más restrictivo se aplica al confirmarse. Un aumento de límite queda pendiente hasta que se estima haber alcanzado la señal.

Para ese aumento, la distancia inicial se toma de la fila 7 si pertenece al intervalo [0.15, 4.0] m; de otro modo se usa 2.5 m. Una nueva lectura válida y menor puede reducir la distancia pendiente. Después se integra el avance con el módulo de la velocidad:

<div class="mod-eq">\[d_{p,k+1}=d_{p,k}-|v_k|T_s,\qquad T_s=\frac{1}{30}\;\mathrm{s}.\]</div>

Cuando <span class="arch-math">\(d_p\leq0\)</span>, se aplica el límite pendiente. Esta aproximación usa la magnitud de la velocidad, no una distancia recorrida sobre el grafo ni una comprobación independiente del sentido de marcha. El objetivo es no permitir una aceleración anticipada al detectar una señal más permisiva.

#### 2. Conversión de velocidades y margen preventivo

Para una escala geométrica 1:10, la conversión nominal elegida es:

<div class="mod-eq">\[v_{\mathrm{escala}}=\frac{V_{\mathrm{km/h}}}{3.6\cdot10}.\]</div>

De ahí se obtiene 20 km/h → 0.5556 m/s. Para 50 km/h la conversión daría 1.3889 m/s, pero la implementación final fija **1.00 m/s** como referencia experimental; no utiliza 1.3889 m/s. Sin señal confirmada se emplea 1.30 m/s. La referencia de intervención se adelanta mediante un margen de 0.035 m/s:

<div class="mod-eq">\[v_r=v_{\mathrm{lim}}-m,\qquad e_k=v_r-|v_k|,\qquad m=0.035\;\mathrm{m/s}.\]</div>

| Límite reconocido | Referencia efectiva | Umbral de corte de tracción |
|---|---:|---:|
| Sin señal | 1.300 m/s | 1.265 m/s |
| 20 km/h | 0.5556 m/s | 0.5206 m/s |
| 50 km/h | 1.000 m/s | 0.965 m/s |

El margen proporciona una intervención anticipada frente a la inercia y los retardos del sistema; no constituye una garantía de que la velocidad nunca supere el límite.

#### 3. Ley de control PI en tiempo discreto

El PI clásico combina un término proporcional al error actual y uno integral al error acumulado. En este prototipo se discretiza mediante la suma rectangular del error del paso actual y se emplea como **techo** de aceleración. Definiendo la saturación como:

<div class="mod-eq">\[\operatorname{sat}_{[a,b]}(z)=\min\bigl(b,\max(a,z)\bigr),\]</div>

la actualización, cuando existe una solicitud positiva, velocidad finita, asistencia activa y error positivo, es:

<div class="mod-eq">\[\begin{aligned}I_k&=\operatorname{sat}_{[0,I_{\max}]}(I_{k-1}+e_kT_s),\\u_{P,k}&=K_P e_k,\\u_{I,k}&=K_I I_k,\\u_{\mathrm{cap},k}&=\operatorname{sat}_{[0,u_{\max}]}(u_{P,k}+u_{I,k}).\end{aligned}\]</div>

El término proporcional reacciona a la diferencia instantánea: cuanto más cerca está el coche del umbral, menor es su contribución. El término integral acumula el error positivo con el tiempo, compensando en parte el esfuerzo de tracción necesario para avanzar. Su acumulación se limita a 1.0 m y se reinicia al cortar tracción, entrar en manual, recibir una solicitud no positiva o detectar velocidad inválida. Se trata de una protección sencilla contra la acumulación integral; no implementa realimentación anti-windup por diferencia de saturación.

| Parámetro | Valor en el SLX | Interpretación |
|---|---:|---|
| `DT` | 1/30 s | Periodo de actualización |
| `KP` | 0.45 | Tracción normalizada por m/s de error |
| `KI` | 0.12 | Tracción normalizada por m de error integrado |
| `I_MAX` | 1.0 m | Tope de integral |
| `THR_MAX` | 0.20 | Magnitud máxima del mando normalizado |
| `MARGEN` | 0.035 m/s | Adelanto del umbral de intervención |

No se implementa un término derivativo. Un PI es una elección coherente para este limitador: utiliza el error presente y acumulado sin diferenciar una velocidad susceptible de ruido. Esta es una justificación de diseño, no una comparación experimental PI frente a PID.

#### 4. Arbitraje: el PI no puede acelerar por cuenta propia

Primero se satura el mando recibido de la cadena longitudinal a ±0.20. La salida del bloque es:

<div class="mod-eq">\[\begin{aligned}u_s&=\operatorname{sat}_{[-0.20,0.20]}(u_{\mathrm{entrada}}),\\u_{\mathrm{out}}&=\begin{cases}u_s,&m_{\mathrm{modo}}<0.5\text{ o }u_s\leq0,\\0,&\text{velocidad inválida o }e_k\leq0,\\\min(u_s,u_{\mathrm{cap},k}),&\text{en otro caso}.\end{cases}\end{aligned}\]</div>

En modo manual, además, el selector final del vehículo toma el `throttle` manual en vez de `throttle_adas`. Si el conductor o el gestor de maniobras solicita cero o reversa, la función conserva esa orden saturada. Si la velocidad llega al umbral, corta la tracción positiva y reinicia la integral. **No aplica frenado activo ni calcula una aceleración autónoma.** La desaceleración depende de la dinámica física del QCar.

```matlab
% Fragmento original de limitador_velocidad_adas_qcar1
e = (v_lim_mps-MARGEN)-v;
if e <= 0
    throttle_out = 0;
    integ = 0;
    return;
end
integ = min(max(integ+e*DT,0),I_MAX);
u_cap = min(max(KP*e + KI*integ,0),THR_MAX);
throttle_out = min(throttle_out,u_cap);
```

#### 5. Ejemplo numérico del limitador

Supóngase que se confirmó el límite de 20 km/h, la velocidad es 0.40 m/s, se solicita un throttle de 0.15 y la integral anterior es cero. Es un cálculo ilustrativo de una iteración, no una medición experimental.

<div class="mod-eq">\[\begin{aligned}e_k&=0.55556-0.035-0.40=0.12056\;\mathrm{m/s},\\I_k&=0+0.12056/30=0.00402\;\mathrm{m},\\u_P&=0.45(0.12056)=0.05425,\\u_I&=0.12(0.00402)=0.00048,\\u_{\mathrm{out}}&=\min(0.15,0.05473)=0.05473.\end{aligned}\]</div>

Si se solicita 0.03 en esas condiciones, se conserva 0.03; si se alcanza 0.5206 m/s o más, el mando positivo pasa a cero. Así se mantiene la autoridad longitudinal del conductor dentro de la restricción calculada.

Código: [limitador_velocidad_adas_qcar1 (.m)]({{ '/assets/arquitectura/matlab/limitador_velocidad_adas_qcar1.m' | relative_url }}).

## Asistencia lateral

`MATLAB Function6` ejecuta `adas_carril`. Su objetivo no es conducir de manera autónoma por una ruta, sino ayudar al conductor a permanecer en su carril mediante un **seguidor Stanley modificado con control compartido**. La referencia es un mapa dirigido construido previamente con VICON. En el cableado guardado, la pose de entrada proviene directamente de VICON, no del EKF.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/05-adas-carril.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/05-adas-carril.png' | relative_url }}" alt="Figura 18. Control lateral y sus conexiones reales: pose VICON, mapa y giro del conductor"></a><figcaption>Figura 18. Control lateral y sus conexiones reales: pose VICON, mapa y giro del conductor · Seleccionar para ampliar.</figcaption></figure>

#### 1. Señales de entrada y representación del carril

| Entrada | Descripción |
|---|---|
| `steer_drv` | Giro solicitado por el conductor en radianes |
| `pose` | Vector [x, y, theta] en el marco VICON |
| `nuevo` | Indicador de recepción de una nueva pose |
| `vel` | Velocidad del motor en cuentas/s (`vel_count`) |
| `marcha` | 1 avance, 0 neutral, −1 reversa |
| `mapa` | Matriz `MAPA_QCAR` de N × 5: x, y, theta, curvatura, distancia al cruce |

Cada nodo <span class="arch-math">\(i\)</span> del mapa representa la geometría local del centro del carril:

<div class="mod-eq">\[M_i=(x_i,y_i,\theta_i,\kappa_i,d_{\mathrm{cruce},i}).\]</div>

El ángulo cero apunta hacia +Y y es positivo a la izquierda. La curvatura <span class="arch-math">\(\kappa_i\)</span> se expresa en m⁻¹; su signo indica el sentido de la curva. La velocidad usada por el seguidor se obtiene de las cuentas del encoder:

<div class="mod-eq">\[v=\left|K_v\,\mathrm{vel}\right|,\qquad K_v=\frac{1}{720\cdot4}\frac{13\cdot19}{70\cdot37}\,2\pi(0.033).\]</div>

El factor incorpora las constantes de resolución, transmisión y radio de rueda del código. La función utiliza el módulo de la velocidad y comprueba por separado que la marcha sea de avance.

#### 2. Punto de control adelantado y elección del nodo

El sistema evalúa la posición del frente del vehículo, a 0.15 m del centro. Con la convención angular de VICON:

<div class="mod-eq">\[\begin{aligned}x_f&=x-L_f\sin\theta,\\y_f&=y+L_f\cos\theta,\qquad L_f=0.15\;\mathrm{m}.\end{aligned}\]</div>

Para cada nodo se calcula la distancia al frente y la diferencia angular envuelta al intervalo de −π a π:

<div class="mod-eq">\[\begin{aligned}\Delta x_i&=x_f-x_i,&\Delta y_i&=y_f-y_i,\\d_i&=\sqrt{\Delta x_i^2+\Delta y_i^2},\\\Delta\theta_i&=\operatorname{atan2}\bigl(\sin(\theta-\theta_i),\cos(\theta-\theta_i)\bigr).\end{aligned}\]</div>

Se descartan nodos a más de 0.30 m o con diferencia de rumbo superior a 1.2 rad. Entre los elegibles, el coste de selección incorpora tanto la proximidad como la intención de giro:

<div class="mod-eq">\[\begin{aligned}J_i&=d_i+K_{\mathrm{int}}\left|\arctan(L\kappa_i)-s\,\delta_d\right|,\\i^*&=\operatorname{arg\,min}_i J_i.\end{aligned}\]</div>

Aquí L = 0.256 m es la distancia entre ejes, <span class="arch-math">\(K_{\mathrm{int}}=0.10\;\mathrm{m/rad}\)</span>, s = 1 es el signo de dirección configurado y <span class="arch-math">\(\delta_d\)</span> es el giro del conductor saturado a ±0.5 rad. El término anticipativo de curvatura favorece, en una bifurcación, el ramal compatible con el giro solicitado. No constituye un planificador de rutas: se evalúan todos los nodos elegibles sin recorrer explícitamente `MAPA_EDGES`.

#### 3. Error lateral y error angular

Para el nodo elegido, la tangente y la normal hacia la izquierda son:

<div class="mod-eq">\[\mathbf{t}_i=\begin{bmatrix}-\sin\theta_i\\\cos\theta_i\end{bmatrix},\qquad\mathbf{n}_i=\begin{bmatrix}-\cos\theta_i\\-\sin\theta_i\end{bmatrix}.\]</div>

El error lateral se obtiene proyectando la diferencia de posición sobre la normal. El código incluye una compensación geométrica de curvatura porque el punto de control se encuentra adelantado respecto al centro. Además, corrige la diferencia angular por la variación aproximada del rumbo a lo largo de ese adelanto:

<div class="mod-eq">\[\boxed{e_{\mathrm{lat}}=-\Delta x_i\cos\theta_i-\Delta y_i\sin\theta_i+\tfrac12\kappa_i L_f^2}\]</div>
<div class="mod-eq">\[\boxed{e_\psi=\Delta\theta_i+\kappa_iL_f}\]</div>

También se calcula el error lateral del centro del vehículo respecto al mismo nodo:

<div class="mod-eq">\[e_{\mathrm{cen}}=-(x-x_i)\cos\theta_i-(y-y_i)\sin\theta_i-\tfrac12\kappa_iL_f^2.\]</div>

El signo positivo indica desplazamiento o rumbo hacia la izquierda según la convención del modelo. Para determinar el riesgo de acercarse al borde se toma el peor de los dos errores laterales:

<div class="mod-eq">\[a=\max(|e_{\mathrm{lat}}|,|e_{\mathrm{cen}}|).\]</div>

#### 4. Ley Stanley modificada

El seguidor combina un término anticipativo de curvatura y dos términos de realimentación, uno angular y otro lateral. La relación cinemática del modelo bicicleta <span class="arch-math">\(\kappa=\tan\delta/L\)</span> permite obtener un giro nominal para una curva, aun cuando los errores sean pequeños. La ley implementada, antes de saturar, es:

<div class="mod-eq">\[\boxed{\delta_c^{\mathrm{raw}}=\arctan(L\kappa_i)-K_\psi e_\psi-\arctan\!\left(\frac{K_{\mathrm{lat}}e_{\mathrm{lat}}}{v+v_0}\right)}\]</div>

| Término | Función |
|---|---|
| <span class="arch-math">\(\arctan(L\kappa_i)\)</span> | Feedforward: anticipa el giro requerido por la curvatura local |
| <span class="arch-math">\(-K_\psi e_\psi\)</span> | Corrige el rumbo del vehículo respecto al carril |
| <span class="arch-math">\(-\arctan(K_{\mathrm{lat}}e_{\mathrm{lat}}/(v+v_0))\)</span> | Corrige el desplazamiento lateral; la velocidad modifica la intensidad de la respuesta |

El parámetro v₀ = 0.30 m/s evita una división por cero y suaviza la respuesta a velocidad baja. Con la convención configurada, un error lateral positivo produce un término correctivo hacia la derecha. El mando del seguidor queda limitado a ±0.5 rad (~28.65°):

<div class="mod-eq">\[\delta_c=s\,\operatorname{sat}_{[-0.5,0.5]}(\delta_c^{\mathrm{raw}}).\]</div>

#### 5. Zonas de intervención y tolerancia en bifurcaciones

El QCar tiene un ancho de 0.21 m y el carril un ancho de 0.36 m. La distancia lateral nominal entre el vehículo centrado y el borde es:

<div class="mod-eq">\[E_B=\frac{0.36-0.21}{2}=0.075\;\mathrm{m}.\]</div>

Lejos de intersecciones, la zona libre es ±0.03 m. La intervención aumenta entre 0.03 y 0.075 m. Cerca de bifurcaciones, donde las trayectorias pueden separarse, la función amplía progresivamente esas tolerancias. Para la distancia al cruce del nodo seleccionado:

<div class="mod-eq">\[\begin{aligned}f&=\operatorname{sat}_{[0,1]}\!\left(\frac{0.45-d_{\mathrm{cruce}}}{0.45-0.20}\right),\\e_L&=0.03+f(0.10-0.03),\\e_B&=0.075+f(0.20-0.075).\end{aligned}\]</div>

| Situación | Zona libre eL | Umbral eB |
|---|---:|---:|
| Lejos del cruce (≥ 0.45 m) | 0.030 m | 0.075 m |
| Transición (ejemplo: 0.325 m) | 0.065 m | 0.1375 m |
| Dentro de la zona (≤ 0.20 m) | 0.100 m | 0.200 m |

El peso objetivo de asistencia se calcula por interpolación saturada:

<div class="mod-eq">\[w^*=\operatorname{sat}_{[0,1]}\!\left(\frac{a-e_L}{e_B-e_L}\right).\]</div>

Con w* = 0 no se solicita corrección y con w* = 1 se solicita la máxima contribución del seguidor. El estado de invasión se activa cuando a > eB, aunque ese criterio es geométrico y no una medición directa del contacto de una llanta con la línea.

#### 6. Control compartido y transiciones suaves

Para evitar cambios bruscos del mando, el peso persistente no cambia instantáneamente al valor objetivo durante una corrección válida. Se limita su incremento y decremento por muestra:

<div class="mod-eq">\[w_k=w_{k-1}+\operatorname{sat}_{[-3T_s,6T_s]}(w^*-w_{k-1}).\]</div>

A 30 Hz puede aumentar hasta 0.20 por paso y disminuir hasta 0.10 por paso. El mando preliminar combina la intención del conductor y el giro del seguidor:

<div class="mod-eq">\[\boxed{\delta_{\mathrm{mix}}=(1-w_k)\delta_d+w_k\delta_c}\]</div>

La implementación incorpora una restricción adicional: no debilitar el giro del conductor si ya está corrigiendo más intensamente en el sentido que indica el error lateral. En el código, si s·e_lat > 0 se toma el mínimo entre el mando mezclado y el del conductor; en otro caso, el máximo. Cuando w ≤ 0 se impone el mando del conductor.

<div class="mod-eq">\[\delta_{\mathrm{cmd}}=\begin{cases}\delta_d,&w_k\leq0,\\\min(\delta_{\mathrm{mix}},\delta_d),&s\,e_{\mathrm{lat}}>0,\\\max(\delta_{\mathrm{mix}},\delta_d),&\text{en otro caso}.\end{cases}\]</div>

La corrección almacenada es <span class="arch-math">\(\Delta\delta=\delta_{\mathrm{cmd}}-\delta_d\)</span> y la salida final es <span class="arch-math">\(\operatorname{sat}_{[-0.5,0.5]}(\delta_d+\Delta\delta)\)</span>. Ante marcha distinta de avance, pose inválida, falta de nodo elegible o pose sin actualizar durante más de 0.30 s, se fija w = 0 y la corrección almacenada se multiplica por 0.8 en cada iteración; puede existir una corrección residual mientras decae. El selector final decide si aplica `steering_adas` o el giro manual.

```matlab
% Fragmento original del seguidor y la mezcla
s_carril = atan(L_EJES * kappa) - K_PSI * e_psi ...
           - atan(K_LAT * e_lat / (V0 + v));
s_carril = SIGNO_STEER * min(max(s_carril, -STEER_MAX), STEER_MAX);
cmd = (1 - w) * sd + w * s_carril;
```

| Parámetro | Valor en el SLX |
|---|---:|
| K_LAT / K_PSI | 1.5 / 1.0 |
| V0 | 0.30 m/s |
| L_EJES / L_FRENTE | 0.256 / 0.15 m |
| STEER_MAX | 0.5 rad |
| E_LIBRE / E_BORDE | 0.03 / 0.075 m |
| E_LIBRE_X / E_BORDE_X | 0.10 / 0.20 m |
| W_SUBE / W_BAJA | 6 / 3 s⁻¹ |
| D_BUSCA / RUMBO_MAX | 0.30 m / 1.2 rad |
| K_INTENC / T_POSE | 0.10 m/rad / 0.30 s |

#### 7. Ejemplo numérico del control de carril

Supóngase un tramo recto lejos de intersecciones, e_lat = 0.06 m, e_cen = 0.04 m, e_psi = 0.05 rad, v = 0.50 m/s, giro manual de 0.10 rad y peso anterior cero. Los valores son ilustrativos, no registros de una vuelta.

<div class="mod-eq">\[\begin{aligned}\delta_c&=0-0.05-\arctan\left(\frac{1.5(0.06)}{0.30+0.50}\right)\approx-0.1620\;\mathrm{rad},\\w^*&=\frac{0.06-0.03}{0.075-0.03}=0.6667,\\w_k&=\min(0.6667,6/30)=0.20,\\\delta_{\mathrm{mix}}&=0.80(0.10)+0.20(-0.1620)\approx0.0476\;\mathrm{rad}.\end{aligned}\]</div>

En esta primera muestra el sistema reduce el giro hacia la izquierda, sin exigir un cambio instantáneo al giro correctivo completo. Si el error permanece, el peso puede aumentar en muestras posteriores. El código selecciona el mínimo entre 0.0476 y 0.10, por lo que la salida es 0.0476 rad. El resultado real depende de la evolución de la pose y del mando humano.

#### 8. Estados y validación del controlador lateral

| Estado | Interpretación programada |
|---|---|
| 0 — LIBRE | Dentro de la zona libre y sin peso residual significativo |
| 1 — CORRIGIENDO | Peso objetivo positivo o peso previo > 0.02, sin superar el borde |
| 2 — INVASIÓN | Desviación geométrica superior al umbral del borde |
| 3 — SIN_REF | Pose inválida, antigua o sin nodo elegible |
| 4 — INHIBIDO | Marcha distinta de avance |

Para evaluar experimentalmente la intervención se pueden registrar `e_lat`, `e_psi`, `peso`, `estado`, el giro manual y el asistido en función de `time_simulation`. Los indicadores recomendados son la proporción de muestras fuera del umbral, el error lateral RMS, la duración de las intervenciones y la comparación entre modos. La interpretación debe considerar la ampliación de tolerancias en cruces y la validez de la pose. Estos indicadores son propuestas de evaluación, no resultados calculados aquí. Los parámetros corresponden al código guardado y no demuestran estabilidad o seguridad garantizada fuera de la pista.

Código: [adas_carril (.m)]({{ '/assets/arquitectura/matlab/adas_carril.m' | relative_url }}).

### Arbitraje final y QCar

`Switch`, `Switch3` y `Switch1` seleccionan respectivamente tracción, dirección y luz de freno entre las señales manuales y asistidas, según `modo_final > 0.5`. `MinMax` combina `brakeLights` y `luz_paro_senalamientos` para formar `brakeLightsAdas`. `Mux1` construye `motorCMD` y `Mux7` reúne los ocho indicadores. `basicQCarIO1` encapsula la interfaz de hardware QUARC: HIL Initialize, HIL Read y HIL Write, saturación de comando, filtrado y desenvolvimiento de cuentas. Devuelve corriente, voltaje de batería, velocidad de motor y encoder. El gain de velocidad produce `Vel` en m/s para los predictores y PI; `vel_count` conserva cuentas/s para el controlador lateral.

<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/15-qcar-io.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/15-qcar-io.png' | relative_url }}" alt="Figura 22. Selectores manual/ADAS, indicadores e interfaz de actuadores"></a><figcaption>Figura 22. Selectores manual/ADAS, indicadores e interfaz de actuadores · Seleccionar para ampliar.</figcaption></figure>

## Evidencia audiovisual de iluminación
<div class="q-media"><video controls playsinline preload="none" poster="{{ '/assets/videos/direccionales.jpg' | relative_url }}" aria-label="Accionamiento de direccionales desde el volante"><source src="{{ '/assets/videos/direccionales.mp4' | relative_url }}" type="video/mp4">Tu navegador no admite el video HTML5.</video><p><strong>Accionamiento de direccionales desde el volante</strong> · 26.6 s, edición acelerada 2×. Se observa el mando humano y la iluminación del QCar; no se mide latencia con esta edición. <a href="{{ '/assets/videos/direccionales.mp4' | relative_url }}">Abrir MP4</a></p></div>

La predicción se explica en [Señalamientos]({{ '/docs/predictor-senales.html' | relative_url }}) y [Semáforos]({{ '/docs/predictor-semaforos.html' | relative_url }}).

---
[Arquitectura general e inventario del SLX]({{ '/docs/arquitectura.html' | relative_url }}) · [Interfaces y código fuente]({{ '/docs/interfaces.html' | relative_url }})
