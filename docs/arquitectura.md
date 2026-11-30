---
layout: default
title: Arquitectura en Simulink
parent: Documentación
nav_order: 2
---
# Arquitectura en Simulink

El QCar1 comparte la conducción con quien opera el volante. El circuito longitudinal limita la tracción ante una infracción prevista o una señal de velocidad. El circuito lateral corrige la dirección cuando el vehículo se acerca al borde de su carril. Ambos llegan a los selectores de mando antes de la interfaz física. Esta descripción sigue los cables, las etiquetas Goto/From y las funciones de `QCar1_hardware_deteciones4(4).slx`. El modelo guardado configura el solver `ode3` con paso fijo de 1/30 s.

![Diagrama que sigue las detecciones RGB-D hasta el control longitudinal y la pose VICON hasta el control lateral. Ambas ramas convergen en los selectores de mando.]({{ '/assets/img/arquitectura-control.svg' | relative_url }})

*Figura 1. Recorrido del mando en el SLX. Las etiquetas de los bloques y señales permiten localizar cada conexión. El envío de luces y la adquisición de odometría se describen por separado.*

## De la cámara a la matriz de objetos

1. `RGB` entrega `rgb_frame`. En `OBJECT DETECTION`, `Image Compress1` comprime la imagen y `Stream Client3` la envía al servidor Python por TCP 18006. La respuesta llega por 18007 a `Stream Client5`. `Reshape1` reconstruye hasta diez columnas de objetos.
2. `ADD DISTANCE` combina `inference` (6 × 10), `depth_frame`, `intrin_rgb` e `intrin_depth`. Proyecta una región interior de la caja RGB al plano de profundidad mediante los intrínsecos y estima la distancia con píxeles válidos. Esta aproximación depende de la correspondencia geométrica entre ambas cámaras.
3. En `matrix_detection` (7 × 10), las filas contienen clase, confianza, coordenadas de la caja `x1, y1, x2, y2` en píxeles y distancia en metros. La fila 7 usa 0 para una columna vacía, −1 si falta una medición y 99 para fuera de rango. La clase 0 sí puede ser válida. La confianza distingue un objeto de una columna vacía.

## Del riesgo al pedal aplicado

Las dos redes reciben `matrix_detection`, `Vel` en m/s y el pedal `throttle`. El predictor de señalamientos calcula las banderas `f_stop`, `f_yield` y `f_round` con pesos incrustados. El predictor de semáforos carga pesos y parámetros de normalización con `coder.load('modelo_semaforos.mat', …)` y produce `flag_sem`, `prob_sem`, `color_sem` y `dist_sem`. Una probabilidad pertenece al predictor. El acelerador que llega al vehículo se obtiene después, al resolver prioridades, límites y modo de manejo.

| Situación activada | Intervención de `MATLAB Function2` (`adas_throttle_rna`) | Condición de salida programada |
|---|---|---|
| Alto | Tracción cero y luz de paro. | Acumula 2 s con velocidad inferior a 0.03 m/s, con un máximo total de 8 s. |
| Semáforo | Tracción cero y luz de paro. | Verde (clase 7) continuo por 0.2 s o espera máxima de 15 s. |
| Ceda el paso | Limita el pedal a 0.07 y enciende la luz de paro. | 2 s de intervención. |
| Glorieta | Limita el pedal a 0.07 y enciende la luz de paro. | 1.5 s de intervención. |

Las maniobras se activan por flanco ascendente. Alto tiene prioridad, seguido del semáforo, ceda y glorieta. El corte de tracción envía un comando de acelerador cero. El tiempo de detención física depende de la velocidad y de la dinámica del vehículo.

A continuación, `thr_rna` entra en `LimitadorVelocidad`. Las clases 4 y 5 corresponden a las señales 20 y 50. El bloque confirma una clase con confianza ≥ 0.80 durante tres pasos del modelo, que pueden repetir el mismo fotograma. Aplica el primer límite o uno más restrictivo al confirmarlo. Para aumentar el límite, descuenta de la distancia observada el avance estimado mediante la velocidad. Si falta una distancia válida al iniciar esa espera, adopta 2.5 m.

| Parámetro del PI | Valor del SLX |
|---|---|
| Referencia de pista para 20 / 50 | 0.556 / 1.00 m/s |
| Referencia sin señal | 1.30 m/s |
| Margen bajo la referencia | 0.035 m/s |
| Ganancias proporcional / integral | 0.45 / 0.12 |
| Tope de integral / tracción | 1.0 / 0.20 |

El PI estima cuánto pedal positivo admitir según la diferencia entre velocidad medida y referencia ajustada por el margen. Al llegar a ese umbral, corta tracción. Por debajo, aplica el menor valor entre la petición previa y el techo calculado. Así conserva un paro solicitado antes y permite que el conductor acelere menos.

## Asistencia lateral

`MATLAB Function6` ejecuta `adas_carril`. `Mux4` reúne `x_VICON`, `y_VICON` y `theta_VICON`. Las demás entradas son el giro del conductor, el pulso `new_POSE`, `vel_count` en cuentas/s, la marcha y `GRAFO2`, cuyo valor es `MAPA_QCAR`. La función convierte internamente las cuentas/s a m/s. El mapa contiene una fila por nodo con posición, rumbo, curvatura y distancia al cruce.

El algoritmo evalúa un punto a 0.15 m por delante del centro del vehículo. Busca un nodo cercano con rumbo compatible y usa el giro solicitado para discriminar ramas. A partir de los errores lateral y angular calcula la corrección tipo Stanley con compensación por curvatura. El peso de la asistencia aumenta al acercarse al borde. En tramo normal, la franja libre es ±0.03 m y la corrección alcanza su objetivo máximo a 0.075 m. Junto a una bifurcación admite mayor desviación. Una pose de más de 0.30 s sin actualizar produce el estado `SIN_REF`; reversa y neutral inhiben la asistencia.

## Selección de mando y luces

`volante` entrega pedal, dirección, luces, marcha y botón. `Asistente de voz` intercambia eventos con Python. `GestorModoManejo` retorna al modo manual si se pierde la conexión o faltan datos durante 0.5 s. Los tres selectores evalúan `modo_final > 0.5`. El protocolo admite los valores 1 y 2, que llegan a la misma rama asistida en estos selectores.

| Selector | Modo manual | Rama asistida | Destino |
|---|---|---|---|
| `Switch` | `throttle` | `throttle_adas` | Primer canal de `Mux1` |
| `Switch3` | `steering` | `steering_adas` | Segundo canal de `Mux1` |
| `Switch1` | `brakeLights` | `brakeLightsAdas`, máximo entre luz del conductor y de intervención | Quinto canal de `Mux7` |

`basicQCarIO1` recibe el vector motor y las ocho salidas de iluminación. Sus lecturas de encoder cierran la realimentación. Las ramas `VISUAL ODOMETRY`, `Eye Fish Frontal`, `MATLAB Function7` y el predictor duplicado de semáforos con sufijo `1` aparecen comentados en esta copia. El recorrido descrito corresponde a las ramas habilitadas, según inspección del archivo.

## Origen de la alerta de semáforo

`MATLAB Function1` ejecuta `alerta_semaforo_voz(color_sem, modo, estado)`. El rojo inicia la fase preventiva 1. La combinación de modo de intervención 4 y estado 2 indica maniobra y produce fase 2. El verde rearma la secuencia. La salida lleva la etiqueta **alerta_semaforo** y alimenta la segunda entrada de `alertas_voz`. El bloque vecino `MATLAB Function` empaqueta los estados de alto, ceda y glorieta. La concatenación enviada al puerto 18120 sigue el orden alto, semáforo, ceda, glorieta, canal fijado a cero y estado del limitador.
