---
layout: default
title: "Predicción en semáforos"
nav_order: 52
parent: "Documentación"
---

# Predicción en semáforos
`Copia de Prediccion_infracciones_semaforos_v1.ipynb` toma los semáforos 0/2/7, genera pasadas por intervalos de visibilidad y utiliza el comportamiento observado como etiqueta. Compara variables absolutas y relativas al acercamiento, bosque aleatorio, MLP y regla de referencia. Usa `StratifiedGroupKFold` de cinco particiones agrupadas por pasada.
## Inferencia desplegada
`ADAS_RNA_semaforos` carga `modelo_semaforos.mat` con `coder.load`, convierte entradas a double, mantiene historial de 61 muestras y calcula cambios de pedal/velocidad, tamaño de caja, color, distancia y referencias previas. CONF_MIN=0.5; HOLD=15; GAP=45; NREF=60; NCONSEC=15 (0.5 s nominal); DIST_CRUCE=2.2 m en geometría de pista. La red 32→16→1 entrega probabilidad y una bandera retenida hasta verde o pérdida prolongada. El umbral temporal es de muestras de Simulink, no necesariamente imágenes independientes.

| | Sin alerta | Alerta |
|---|---:|---:|
| Respetó | 24 | 14 |
| Infracción | 4 | 37 |
79 pasadas; precisión 0.73, recall 0.90, F1 positivo ~0.80 según lámina 32. F1 macro de la red relativa 0.789±0.023 (notebook y lámina 38).
## Comparación experimental del notebook
| Modelo | F1 macro por pasada |
|---|---|
| Bosque, absolutas | 0.832 ± 0.011 |
| Red, absolutas | 0.803 ± 0.026 |
| Bosque, relativas | 0.816 ± 0.029 |
| Red, relativas (final) | 0.789 ± 0.023 |
| Regla dvel_ref (referencia) | 0.860 ± 0.018 |
La regla simple supera la red en esta evaluación; no se puede afirmar superioridad de la MLP. Se eligieron variables relativas para representar cambios respecto al comportamiento previo; hacen falta más vueltas y pruebas por conductor para demostrar generalización.

## Conexión real en Simulink
En la captura ADAS FINAL, flag_sem y color_sem llegan a la lógica de intervención, mientras prob_sem y dist_sem quedan disponibles para evaluar la predicción. alerta_semaforo_voz combina color y estado para generar la señal de audio.
[Ver captura 04: ADAS FINAL]({{ '/assets/capturas/04-adas-final.png' | relative_url }}).
