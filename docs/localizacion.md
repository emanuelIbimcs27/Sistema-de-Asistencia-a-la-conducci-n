---
layout: default
title: Fusión de sensores en Simulink
parent: Documentación
nav_order: 32
---

# Fusión de sensores en Simulink

Un barrido LiDAR tarda en procesarse en Python. Mientras llega el resultado, el vehículo ya se desplazó. Para integrar ambas mediciones, el bloque `kalman pose/MATLAB Function` recuerda dónde estimó que estaba el QCar al capturar cada barrido. Así puede comparar dos mediciones del mismo desplazamiento.

## Conexiones que llegan al filtro

| Puertos de `kalman pose` | Origen en el modelo | Significado |
|---|---|---|
| 1, `icp_in` | `LIDAR Odometry`, salida 1. `Stream Client` recibe por 18021 | Seis dobles con contador, secuencia del ancla, secuencia actual, Δx, Δy y Δθ. La etiqueta interna `LiDAR_pose` transporta este paquete de incrementos. |
| 2 y 3, `new_scan` y `seq_scan` | Pulso del sensor y contador del empaquetador LiDAR | Asocian al barrido una copia del estado de pose. |
| 4–6, `x_wheel_in`, `y_wheel_in` y `theta_wheel_in` | Las tres salidas de pose de `WHEEL Odometry` | El bloque de rueda integra desplazamiento del encoder y giro medido por `wz_IMU`. |
| 7, `yaw_imu_in` | `From15 [theta_wheel]` | En la copia guardada se conecta el mismo rumbo integrado de rueda y giroscopio. La predicción usa la diferencia sucesiva de `theta_wheel`. |
| 8, `Ts_in` | Constante `qc_get_step_size` | Paso del modelo para la propagación de incertidumbre. |

## Una actualización del EKF

1. **Predicción.** El bloque proyecta el desplazamiento de rueda sobre su dirección de avance y calcula el cambio angular envuelto entre muestras sucesivas. Actualiza X e Y usando el rumbo intermedio, propaga el ángulo y actualiza la covarianza. La convención geométrica es cero hacia +Y.
2. **Memoria de barridos.** En cada pulso nuevo guarda una copia de X, Y y θ con su secuencia, en una memoria circular de 40 posiciones. También conserva las covarianzas cruzadas necesarias para que una observación de un tramo pasado ajuste la estimación presente.
3. **Correspondencia temporal.** Un paquete ICP nuevo identifica dos secuencias. El filtro localiza ambas con tolerancia de secuencia cero y calcula su desplazamiento predicho en el marco del barrido ancla. La innovación es la diferencia con el desplazamiento medido, con el error angular envuelto.
4. **Aceptación.** Si faltan secuencias, hay valores no finitos o la innovación supera la compuerta normalizada, se registra un rechazo. El umbral guardado para el estadístico cuadrático es 16.27. Para las mediciones aceptadas, se usa la actualización de covarianza de Joseph.
5. **Corrección restringida.** La revisión guardada configura `MODO = 1` y `USAR_RUEDA = true`. Anula las filas de ganancia que modificarían el rumbo, los parámetros de escala y sesgo y el rumbo de las copias históricas. El ICP corrige posición y el rumbo sigue la estimación encoder–giroscopio.

## Qué mostrar en una prueba

`kalman pose` entrega el vector de pose mediante la etiqueta `Pose_EFK` y transmite tres dobles al comparador por TCP 18005. Las salidas diagnósticas internas `n_icp` y `n_rech` contabilizan las actualizaciones aceptadas y rechazadas. Una gráfica XY de Wheel, LiDAR, EKF y VICON puede acompañarse con estos contadores durante un cruce o una curva para interpretar si el filtro recibió correcciones.

Para evaluar el estimador debe distinguirse su trayectoria de la pose que usa el actuador. En el SLX entregado, `Mux4` lleva X, Y y θ de **VICON** a la asistencia de carril. Por tanto, una vuelta con buena asistencia lateral demuestra el funcionamiento de ese circuito con referencia óptica. El desempeño de la fusión se mide por separado en las trayectorias emparejadas.

<figure><img src="{{ '/assets/figuras/odometrias.jpg' | relative_url }}" alt="Visualización de trayectorias presentada por el equipo"><figcaption>Pantalla de comparación incluida en la lámina 27. La imagen ilustra el procedimiento. Para calcular RMSE hacen falta muestras temporales emparejadas.</figcaption></figure>
