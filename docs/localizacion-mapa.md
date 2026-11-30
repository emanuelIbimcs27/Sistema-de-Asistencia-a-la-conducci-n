---
layout: default
title: Localización y mapa de la pista
parent: Documentación
nav_order: 31
---

# Localización y mapa de la pista

El proyecto usa VICON para registrar la geometría de la pista y para comparar estimadores de pose. En una vuelta de mapeo interesa conservar la forma del carril y el sentido de circulación. En una vuelta de comparación interesa medir cuánto se separan la odometría de ruedas, el LiDAR y el EKF de la trayectoria de referencia.

## Puente VICON

En la PC de captura, `vicon.py` se conecta al servicio DataStream en `localhost:801` mediante `vicon_dssdk`. El sujeto y segmento configurados en los archivos son `Qcar2`. Es el nombre del cuerpo rígido registrado en VICON. El script valida ambos nombres, omite frames repetidos y mediciones ocluidas, y convierte X e Y de milímetros a metros. El modelo de Simulink abre la conexión a la PC VICON en TCP 18001. Cada muestra contiene tres `double` little-endian (24 bytes) y el envío está limitado a 30 Hz.

El tercer valor enviado es `rot[2]`, la componente Z de la rotación Euler XYZ del SDK, en radianes. Aunque el script declara una referencia angular de −3.1152 rad, el valor enviado conserva el ángulo original del tracker. Para relacionarlo con el rumbo que usa el mapa, conviene ilustrar dónde se corrige la referencia en el modelo y mostrar una medición con el vehículo apuntando a +Y.

## Del recorrido al grafo

1. En el equipo de mapeo, abrir `python qcar_map2.py`. El programa espera la pose que Simulink reenvía al puerto 18004.
2. Conducir por el centro de los carriles en el sentido permitido. En una bifurcación, registrar cada salida que deba aparecer. Para recolocar el vehículo, pulsar **P** antes de moverlo y volver a pulsar **P** para iniciar otro segmento. La separación evita dibujar una conexión ficticia durante el traslado.
3. Cerrar la ventana de grabación. El programa guarda las muestras con su segmento y remuestrea la trayectoria con un paso predeterminado de 0.05 m. Fusiona pasadas próximas entre sí cuando cumplen criterios de distancia (0.12 m) y rumbo (30°). Registra aristas dirigidas según el orden de recorrido; un salto superior a 0.30 m separa segmentos.
4. Revisar la gráfica de nodos y conexiones. Los nodos sin salida o sin entrada permiten localizar extremos abiertos. Tras modificar parámetros se puede reconstruir el mapa desde el CSV crudo con `python qcar_map2.py --reprocesar archivo_crudo.csv`.

| Producto con prefijo predeterminado | Uso |
|---|---|
| `qcar_map_raw_<fecha>_<hora>.csv` | Conserva tiempo, x, y, theta y número de segmento de la grabación. |
| `qcar_map.json` | Reúne parámetros, nodos y aristas para otros procesos. |
| `qcar_map_nodos.csv` | Contiene ID, x, y, rumbo, curvatura, distancia al cruce y número de pasadas. |
| `qcar_map_edges.csv` | Contiene origen, destino y longitud en metros de cada conexión. |
| `qcar_map.png` | Permite inspeccionar el trazado construido sobre la trayectoria. |

### Carga en Simulink

Desde el directorio de los dos CSV, ejecutar `cargar_mapa_qcar` en MATLAB antes de compilar. El script construye `MAPA_QCAR` (N × 5) con `[x, y, theta, kappa, d_cruce]` y `MAPA_EDGES` (M × 3) con `[origen, destino, longitud]`. Los índices de las aristas pasan de base cero en Python a base uno en MATLAB.

El bloque Constant entrega `MAPA_QCAR` a la asistencia de carril. El rumbo indica cero hacia +Y y giro positivo a la izquierda. La curvatura se expresa en m⁻¹. La distancia al cruce se calcula a lo largo de las conexiones hasta una bifurcación o unión, buscando en ambos sentidos. Así, el controlador recibe una indicación de proximidad a intersecciones, además del punto central y la orientación del carril. El cargador conserva `MAPA_EDGES` para trabajo de planeación.

## Odometría LiDAR

`lidar_odometry(1).py` escucha en 18020. Cada paquete empieza con `LICP`, secuencia y número de puntos. Siguen tres arreglos `float32` de distancia, ángulo y calidad. Con 360 puntos, la longitud es 12 + 3 × 360 × 4 = **4 332 bytes**. NumPy y SciPy convierten los retornos válidos al marco del vehículo, con +Y hacia el frente y +X hacia la derecha. El filtro inicial admite distancias de 0.18 a 7 m y calidad de al menos 0.05.

El ICP punto a línea compara el escaneo nuevo con el último escaneo aceptado. Ajusta el desplazamiento reduciendo distancias a líneas locales. La ponderación de Huber reduce el peso de residuos grandes. Una comprobación de solapamiento, residuo, consistencia con la predicción y registro en sentido inverso permite rechazar alineamientos dudosos. Mientras se pierde el registro, se publica una pose predicha por velocidad constante. Tras ocho rechazos consecutivos, un escaneo con geometría suficiente puede iniciar una nueva referencia.

| Destino | Datos y condición de envío |
|---|---|
| Comparador, 18000 | Pose acumulada `[x, y, theta]` como tres `double`. El cliente LiDAR intenta conectarse a `127.0.0.1` por defecto. Si el comparador está en otra PC, ajustar `DESTINO_POSE`. |
| Simulink, 18021 | El servidor LiDAR entrega seis `double` por coincidencia aceptada: contador, secuencia del ancla, secuencia actual, Δx, Δy, Δθ. |
| `lidar_odometry.csv` | Registro local de pose, secuencia y evento de seguimiento. Permite distinguir coincidencias, rechazos y reanclajes. |

## Comparación de las trayectorias

`comparar_odometrias(1).py` abre cuatro sockets para recibir `[x, y, theta]`: VICON en **18004**, ICP en **18000**, ruedas en **18003** y EKF en **18005**. NumPy y Matplotlib permiten superponer las trayectorias y visualizar los errores. El mapeador y el comparador emplean el mismo puerto 18004 por defecto. Para reproducir la configuración original, cerrar el mapeador antes de iniciar el comparador. Para adquirir ambos a la vez se requerirían salidas distintas en Simulink y puertos correspondientes.

Para evaluar cada estimador, se toma la muestra VICON más cercana según el tiempo de recepción, con tolerancia de 0.15 s. La primera coincidencia alinea la posición y el rumbo iniciales. El error de posición es la distancia euclidiana entre la pose alineada y VICON. El error angular usa la diferencia de rumbo envuelta. Por defecto la gráfica dibuja coordenadas originales, de modo que un desplazamiento visible al inicio puede coexistir con un error alineado cercano a cero. Las estadísticas también dependen del desfase de llegada de los paquetes. Al terminar, los pares disponibles se guardan en `errores_lidar.csv`, `errores_wheel.csv` y `errores_ekf.csv`.
