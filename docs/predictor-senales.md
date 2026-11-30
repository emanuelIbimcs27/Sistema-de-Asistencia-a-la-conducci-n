---
layout: default
title: "Predicción en señalamientos"
nav_order: 51
parent: "Documentación"
---

# Predicción en señalamientos
El notebook `Copia de Prediccion_infracciones_senalamientos_v3.ipynb` construye pasadas por alto, ceda y glorieta. Filtra detecciones con confianza mínima 0.50; considera acercamientos a menos de 1.2 m y conserva distancia válida hasta 15 muestras. Extrae características de clase, distancia, caja y evolución del pedal y velocidad. El bloque `ADAS_RNA_senalamientos` usa pesos y normalización incrustados. La presentación resume 12 entradas y una red 32→16→1; verificar el vector final contra el código exportado porque el notebook también explora otras características.

| | Sin alerta | Alerta |
|---|---:|---:|
| Respetó | 115 | 18 |
| Infracción | 12 | 102 |
247 pasadas, validación cruzada de cinco particiones. Precisión 0.85, recall 0.89, F1 ~0.87 (lámina 32). La lámina 38 informa F1 0.865±0.005. Estos son indicadores por pasada, no porcentaje de infracciones evitadas en conducción.

El código incrustado confirma banderas tras 10, 5 y 10 muestras consecutivas para alto, ceda y glorieta, respectivamente; a 30 Hz nominal son aproximadamente 0.33, 0.17 y 0.33 s. No deben confundirse con cuadros independientes de cámara.

Salidas del predictor: `flag_stop`, `flag_yield`, `flag_round`, `prob`, `senal`, `dist_senal`. La red no cambia directamente el acelerador; el bloque `adas_throttle_rna` ejecuta la intervención según banderas y estado.

<figure><a href="{{ '/assets/adas-v2/predictores.jpg' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/predictores.jpg' | relative_url }}" alt="Matrices de confusión de ambas redes, lámina 32"></a><figcaption>Matrices de confusión de ambas redes, lámina 32 · Presentación final del proyecto. Seleccionar para ampliar.</figcaption></figure>

## Conexión real en Simulink
En la captura ADAS FINAL, las tres salidas f_stop, f_yield y f_round se distribuyen a adas_throttle_rna; prob, senal y dist_senal se exponen para observación.
[Ver captura 04: ADAS FINAL]({{ '/assets/capturas/04-adas-final.png' | relative_url }}).
