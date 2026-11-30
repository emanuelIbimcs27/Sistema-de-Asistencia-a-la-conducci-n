---
layout: default
title: Predicción en señalamientos
parent: Documentación
nav_order: 51
---
# Predicción en señalamientos

La red estima la probabilidad de que el conductor incumpla el criterio de pista para ALTO, CEDA o GLORIETA. Una **pasada** es un acercamiento completo a una señal. Los límites de velocidad de 20 y 50 tienen un control independiente. El cuaderno `Prediccion_infracciones_senalamientos_v3` obtiene sus etiquetas a partir de la conducción medida. Una misma vuelta puede contener aciertos e infracciones aunque su nombre sugiera un único comportamiento.

## Qué aprendió la red

De cada señal se toma la detección válida más cercana con confianza ≥ 0.50. Se separan pasadas cuando la pausa de detección excede 30 muestras; cada pasada requiere al menos cinco observaciones y una distancia válida mínima de 1.2 m o menos. El procesamiento elimina muestras en reversa y puede conservar la última distancia válida durante 15 muestras. El etiquetado examina lo que ocurrió hasta tres segundos después de perder la señal. Las entradas de predicción emplean la aproximación previa.

| Señal | Criterio experimental para asignar infracción | Pasadas respetadas / con infracción |
|---|---|---:|
| ALTO | Acumular menos de 0.5 s con velocidad absoluta inferior a 0.05 m/s en la ventana de observación | 34 / 39 |
| CEDA | Superar 0.50 m/s en la muestra de menor distancia válida | 63 / 32 |
| GLORIETA | Superar 0.65 m/s en la muestra de menor distancia válida | 36 / 43 |

Los 0.5 s del etiquetado de ALTO miden la presencia de una detención en los datos. El tiempo durante el que el actuador sostiene el alto pertenece a la estrategia de control. En CEDA, una pasada a 0.49 y otra a 0.51 m/s reciben etiquetas distintas. Para reducir esta ambigüedad, el cuaderno excluye del entrenamiento los ejemplos entre 0.45 y 0.55 m/s y los conserva en evaluación.

Los nueve CSV produjeron 247 pasadas. De las 12 372 muestras de aproximación, 7 741 quedaron en la zona de decisión. Hubo 22 pasadas respetadas que nunca aportaron una muestra de decisión dentro de la zona. El cuaderno las contabiliza sin alerta en la evaluación por pasada que las incluye.

## De las variables a la decisión

Un bosque aleatorio orienta la selección de variables. El vector final, en el orden que necesita el archivo de pesos, es `es_stop, es_yield, es_round, dist, vel, thr_media, throttle, thr_max_1s, thr_1s, dvel, cx, dvel_1s`. Combina la señal y la geometría de su caja con la evolución de velocidad y acelerador. Se estandariza cada entrada con la media y la escala de entrenamiento. Dos capas de 32 y 16 neuronas con ReLU alimentan una salida sigmoide. El ajuste inicial terminó tras 26 épocas.

![Curvas de aprendizaje del entrenamiento del predictor de señalamientos]({{ '/assets/modelos/aprendizaje-senales.png' | relative_url }})

*Figura 1. Evolución del entrenamiento y la validación en la partición guardada del cuaderno.*

El conteo de confirmación nominal es de 10 muestras para ALTO y GLORIETA y de 5 para CEDA. La evaluación del cuaderno recorre las filas elegibles en orden temporal; para pasadas con menos filas que la ventana nominal acepta una racha del tamaño disponible. Por ello, las rachas offline y los ciclos efectivos de control pueden diferir si hubo detecciones intermitentes.

## Resultados por pasada

El reparto inicial de pasadas fue de 60/20/20 para entrenamiento, validación y prueba. En esa prueba, el F1 de la clase «infracción» fue 0.830 por muestra y 0.913 por pasada. La regla de referencia que usa únicamente velocidad obtuvo 0.855 por muestra. En una evaluación adicional, con cinco particiones agrupadas por pasada y tres semillas, el F1 promedio de la red fue **0.865 ± 0.005 por pasada** y 0.806 ± 0.007 por muestra. La dispersión representa la variación entre repeticiones.

| Primera repetición de validación cruzada | Infracciones detectadas / reales | Falsas alertas / pasadas respetadas | F1 por pasada |
|---|---:|---:|---:|
| ALTO | 37 / 39 | 2 / 34 | 0.949 |
| CEDA | 24 / 32 | 12 / 63 | 0.706 |
| GLORIETA | 41 / 43 | 4 / 36 | 0.932 |

CEDA concentró los errores más frecuentes. La separación por pasada evita mezclar muestras de un mismo acercamiento entre grupos. Varios acercamientos de una misma sesión sí pueden aparecer en distintos grupos, lo que limita las conclusiones sobre conductores o pistas nuevos.

## Paso a Simulink

El cuaderno guarda `modelo_senalamientos.mat` y `modelo_senalamientos.keras`. El MAT incluye pesos, sesgos, `mu`, `sigma`, orden de variables y parámetros de confirmación. La exportación usa la red de la partición inicial. La implementación MATLAB puede reproducir la inferencia por multiplicaciones matriciales, ReLU y sigmoide. La comprobación incluida compara probabilidades de Keras con el cálculo matricial. [Abrir cuaderno de señalamientos](https://colab.research.google.com/drive/1kc6vHBfA0TvA7BPXu-NwfjKPCNajoNqF)
