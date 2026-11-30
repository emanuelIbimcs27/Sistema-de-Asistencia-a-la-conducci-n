---
layout: default
title: "Pruebas, resultados y límites"
nav_order: 80
parent: "Reporte"
---

# Pruebas, resultados y límites

Se usaron vueltas de meta a meta sobre la misma ruta. La evaluación del comportamiento en pista y la validación fuera de línea de las redes emplean unidades distintas.

| Caso | Vueltas previstas | Condición | Pregunta |
|---|---:|---|---|
| A | 20 | Conductor infractor, detección sin intervención | ¿Qué infracciones ocurren con el conductor al mando? |
| B | 20 | Conductor infractor, asistencia activa | ¿Cuántas infracciones persisten al intervenir? |
| C | 10 | Conducción correcta, asistencia activa | ¿Cuántas veces interviene innecesariamente? |

## Cómo se juzgó una maniobra

La posición de VICON ubica los cruces respecto a la pista. Para el semáforo se combina la posición de cruce con el color que registró el detector. En alto, el juez busca una detención de al menos 0.5 s a ≤ 2 m del poste. En ceda y glorieta cuenta el cruce por encima de 0.556 m/s. Para velocidad exige más de 0.3 s consecutivos sobre el límite. Para carril, al menos 0.1 s de invasión en los tramos T1–T3. **La duración mínima del juez y la consigna de detención del controlador representan dos criterios distintos.**

<figure><img src="{{ '/assets/figuras/evaluacion.jpg' | relative_url }}" alt="Ubicación de señalamientos y zonas de evaluación del recorrido"><figcaption>Geometría empleada para valorar cada pasada. Presentación final, lámina 35.</figcaption></figure>

## Resultados reportados

| Indicador | Resultado | Lectura |
|---|---:|---|
| Alto | A: 20/20 · B: 0/16 | Se evaluaron 16 oportunidades con asistencia. La presentación no explica las cuatro oportunidades de diferencia. |
| Cruce en rojo | A: 20/20 · B: 3/20 | La proporción observada pasó del 100 % al 15 % en este recorrido. |
| Intervención innecesaria con conducción correcta | 1 de 50 | La lámina 38 presenta el cociente sin desglosar las 50 observaciones. El protocolo de C contempla 10 vueltas. |
| Red de señalamientos | F1 por pasada 0.865 ± 0.005 | Resumen presentado para el predictor. |
| Red de semáforos | F1 macro 0.789 ± 0.023 | Promedio entre clases. Los dos F1 miden tareas distintas. |

Los conteos de pista proceden de las láminas 35 y 38. No se adjuntaron las trazas A/B/C que permitirían reconstruir cada evento de esta tabla.

## Interacción por voz

La lámina 33 reporta 90 detecciones de la frase de activación en 100 intentos. En 60 minutos de prueba se observaron cero falsas activaciones entre 584 frases. De los 100 intentos del protocolo de comandos se excluyeron tres y se agotó el tiempo en 35. En los 62 restantes se ejecutaron correctamente 45 órdenes (72.6 %). Activar acertó 22/25 y desactivar 23/37. En siete ocasiones el sistema interpretó «desactiva» como «activa». La latencia mediana voz–modo fue de 1.61 s, con p95 de 2.31 s en 56 órdenes. Estos denominadores son necesarios para interpretar qué comportamiento cubre cada porcentaje.

<figure><img src="{{ '/assets/figuras/conductor.jpg' | relative_url }}" alt="Prueba del puesto de conducción y del QCar en pista"><figcaption>Demostración del sistema con un conductor. Fotograma de la lámina 37.</figcaption></figure>

## Limitaciones y trabajo futuro

La pista y el conductor únicos limitan la generalización a otros trazados y estilos de conducción. En curvas cerradas pueden salir del campo de visión las señales de ceda y glorieta. El conjunto de semáforos incluye dos vueltas y deja pocos ejemplos de aproximaciones lentas que terminan en infracción.

Para la siguiente evaluación, la presentación propone grabar más conductores, mantener la clase detectada entre cuadros, registrar frenadas tardías en amarillo y revisar el instante y la intensidad de intervención en ceda y glorieta. En la voz, los ensayos de desactivación permiten priorizar la confusión que invierte una orden.
