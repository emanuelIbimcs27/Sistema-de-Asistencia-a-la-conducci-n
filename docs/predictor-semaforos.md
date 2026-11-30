---
layout: default
title: Predicción en semáforos
parent: Documentación
nav_order: 52
---
# Predicción en semáforos

Al encontrar un semáforo, el predictor compara la reacción reciente del conductor con su conducción previa. Una caída del acelerador o de la velocidad puede anticipar que va a detenerse. La política experimental habilita alertas con rojo o amarillo y fuerza la probabilidad a cero con verde.

## Construcción de las pasadas

El cuaderno usa dos grabaciones de conducción humana: 16 422 muestras en la sesión orientada a incumplir y 15 804 en la sesión orientada a respetar. Conserva el primer semáforo con confianza ≥ 0.50 entre los diez objetos. Una separación mayor de 45 muestras inicia otra pasada. Las distancias inválidas se pueden suplir con la última medida válida hasta 15 muestras. Los pasos en reversa se retiran del conjunto de decisión.

La etiqueta de infracción requiere dos condiciones: que el vehículo no baje de 0.10 m/s durante la aproximación y hasta dos segundos después de la última detección, y que aparezca rojo o amarillo entre las últimas 15 observaciones visibles. Esta definición pertenece al protocolo de la pista. El cuaderno toma las muestras previas a la primera detención y obtiene **4 827 muestras de decisión en 79 pasadas**. Resultan 41 infracciones y 38 pasadas respetadas, seis de ellas con cruce en verde sin detenerse.

## La referencia de cada conductor

La velocidad media lejos de los semáforos fue 0.88 m/s en una sesión y 0.52 m/s en la otra. La velocidad absoluta ofrece al modelo una pista sobre la identidad de la sesión. El diseño final se centra en cambios del pedal y la velocidad respecto de los dos segundos anteriores a la primera detección. Incluye también el tiempo transcurrido desde el avistamiento y desde el cambio de color.

El orden exacto de sus 13 entradas es `es_rojo, es_amarillo, es_verde, dist, ancho, alto, dthr_1s, dvel_05, dvel_1s, t_visto, t_color, dvel_ref, dthr_ref`. La red usa capas densas de 32 y 16 neuronas con ReLU, una salida sigmoide, optimizador Adam y ponderación de clases. El criterio offline exige 15 observaciones elegibles seguidas con probabilidad mayor a 0.5. Si la detección es continua a 30 Hz equivalen a 0.5 s.

## Resultados y alcance

La validación usa cinco particiones agrupadas por pasada y tres semillas. El **F1 macro** promedia por igual los F1 obtenidos para infracción y para respeto. La tabla resume la media y la desviación entre las tres repeticiones.

| Variables y método | F1 macro por pasada |
|---|---:|
| Red, variables relativas elegidas para exportación | 0.789 ± 0.023 |
| Red, variables absolutas y relativas | 0.803 ± 0.026 |
| Bosque aleatorio, variables relativas | 0.816 ± 0.029 |
| Bosque aleatorio, variables absolutas y relativas | 0.832 ± 0.011 |
| Regla de velocidad relativa ajustada en entrenamiento | 0.860 ± 0.018 |

En estas dos grabaciones la regla sencilla consiguió el mayor F1 macro. Para la primera semilla, la red de variables relativas detectó 37 de las 41 infracciones, produjo 14 alertas en las 38 pasadas respetadas y alcanzó una exactitud de 61/79. En las infracciones detectadas, la alerta llegó en promedio **1.43 s antes de la última observación del semáforo**. El registro carece de una marca física de cruce independiente para convertir ese tiempo en anticipación al cruce.

![Matriz de confusión de la red de variables relativas en 79 pasadas]({{ '/assets/modelos/confusion-semaforos.png' | relative_url }})

*Figura 1. Predicciones fuera de entrenamiento para la primera semilla. Las filas indican la etiqueta de la pasada y las columnas, la activación de la alerta.*

## Parámetros que se transfieren al vehículo

Una vez elegidas las variables relativas, se ajustan el escalador y la red con las 79 pasadas y se exporta `modelo_semaforos.mat`. El archivo contiene pesos, sesgos, normalización, orden de variables, ventana de referencia y constantes de confirmación. El cuaderno coteja las probabilidades de Keras con la expresión matricial que puede ejecutar una MATLAB Function. Demostrar la eficacia de la intervención física requiere registros del modo de asistencia, la alerta, el mando al motor y el comportamiento observado en pista. [Abrir cuaderno de semáforos](https://colab.research.google.com/drive/1FEHHo7K_bZ3n46vjvfKJpxbxDFUvP2dX)
