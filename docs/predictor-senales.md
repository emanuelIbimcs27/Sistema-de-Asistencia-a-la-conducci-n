---
layout: default
title: "Predicción en señalamientos"
nav_order: 51
parent: "Documentación"
---

<style>
.mod-hero{background:linear-gradient(125deg,#173842,#28616b);color:#fff;padding:1.35rem 1.55rem;border-radius:12px;margin:1rem 0 1.5rem}.mod-hero h1{color:#fff!important;margin:.25rem 0 .5rem}.mod-hero p{color:#e5f1f2;margin:.25rem 0}.mod-eq{overflow-x:auto;border-left:3px solid #82a9ad;background:#f5f9fa;color:#173c44;padding:.55rem .8rem;margin:.9rem 0;border-radius:4px}.arch-note,.arch-warn{padding:.8rem 1rem;border-left:3px solid #82a9ad;background:#eef5f5;margin:1rem 0;color:#173c44}.arch-warn{border-color:#bd8752;background:#fff6e8}.mod-steps{display:grid;gap:.5rem;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));margin:1rem 0}.mod-steps div{border:1px solid #c7dadd;background:#f4f9f9;border-radius:8px;padding:.7rem}.mod-steps strong{display:block;color:#28616b}
</style>
<script>
window.MathJax = window.MathJax || {tex:{inlineMath:[['\\(','\\)']],displayMath:[['\\[','\\]']]},options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']}};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>

<div class="mod-hero"><p class="q-kicker" style="color:#b8e0df">DOCUMENTACIÓN TÉCNICA · QCAR 1</p><h1>Predicción en señalamientos</h1><p>Construcción de etiquetas, ingeniería de características, inferencia MLP y evaluación agrupada.</p></div>

## Predictor de señalamientos

`ADAS_RNA_senalamientos` recibe `det_in`, `vel_in`, `thr_in`. Identifica alto, ceda y glorieta (clases 6, 8 y 3), utiliza ventanas históricas de velocidad y pedal y selecciona 12 características en el orden del entrenamiento. Normaliza los datos, aplica dos capas ocultas ReLU y una salida sigmoide. Los pesos se almacenan directamente en la función. La zona de decisión es 1.2 m, la confianza mínima 0.5 y la confirmación consecutiva es 10, 5 y 10 pasos para alto, ceda y glorieta respectivamente. La retención de distancia es 15 pasos. Las salidas son `flag_stop`, `flag_yield`, `flag_round`, `prob`, `senal` y `dist_senal`.

Código completo con pesos: [ADAS_RNA_senalamientos (.m)]({{ '/assets/arquitectura/matlab/ADAS_RNA_senalamientos.m' | relative_url }}).

## Definición de pasada y etiquetado
El notebook selecciona la detección más cercana de cada clase con confianza ≥0.5. Una pasada nueva se separa después de más de 30 muestras sin ver la señal; se exigen al menos cinco muestras y distancia mínima de 1.2 m. Se retiene la distancia válida hasta 15 muestras. Se examinan hasta 90 muestras después de perder la señal para etiquetar la conducta; esos datos futuros sirven para la etiqueta, no para inferencia en línea.

| Señal | Criterio experimental de etiqueta de infracción |
|---|---|
| Alto | Tiempo acumulado con magnitud de velocidad menor a 0.05 m/s inferior a 0.5 s |
| Ceda | Velocidad de paso superior a 0.50 m/s |
| Glorieta | Velocidad de paso superior a 0.65 m/s |

Se excluyen del entrenamiento las pasadas de ceda con velocidad de paso entre 0.45 y 0.55 m/s; estos criterios son experimentales, no equivalentes al Reglamento. El controlador alto implementa 2 s de detención, no 0.5 s.

## Características y normalización
Se estudian 15 variables y se seleccionan 12 mediante importancia de Random Forest (90 % acumulado, conservando tipo y distancia). El orden exacto debe coincidir con los pesos: el notebook guarda un orden que difiere en el intercambio de `vel` y `thr_media` del comentario de la función MATLAB. El `IDX` del MATLAB ordena `thr_media` antes que `vel`; cotejar pesos exportados antes de atribuir equivalencia numérica.

| Variables | Interpretación |
|---|---|
| es_stop, es_yield, es_round | Codificación one-hot |
| dist, cx | Distancia y centro horizontal de caja |
| vel, throttle | Estado longitudinal y petición humana |
| thr_media, thr_1s, thr_max_1s | Media 0.5 s, media y máximo 1 s |
| dvel, dvel_1s | Diferencias de velocidad a 0.5 y 1 s |

Los buffers de 31 muestras permiten construir las ventanas; las medias y diferencias capturan la reacción del conductor. El escalador se ajusta solo en train. MLP 12→32→16→1 con ReLU y sigmoide, Adam y entropía cruzada binaria ponderada. Las ecuaciones de inferencia y pérdida son:

<div class="mod-eq">\[z_j=(x_j-\mu_j)/\sigma_j\]</div>

<div class="mod-eq">\[h_1=\max(0,zW_1+b_1),\quad h_2=\max(0,h_1W_2+b_2),\quad p=\frac{1}{1+e^{-(h_2W_3+b_3)}}\]</div>

<div class="mod-eq">\[\mathcal L=-\frac1N\sum_i w_{y_i}[y_i\ln p_i+(1-y_i)\ln(1-p_i)]\]</div>
<figure class="q-evidence"><a href="{{ '/assets/modulos/figuras/senales-pareto.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/modulos/figuras/senales-pareto.png' | relative_url }}" alt="Selección de características por importancia acumulada"></a><figcaption>Selección de características por importancia acumulada · Seleccionar para ampliar.</figcaption></figure>

## Partición, validación y resultados
| Conjunto | Pasadas | Frames |
|---|---:|---:|
| Train | 131 | 4472 |
| Validación | 45 | 1566 |
| Test | 45 | 1510 |

Partición 60/20/20 por pasada con estratificación por señal y etiqueta; cuatro ambiguas quedan fuera de train. Validación cruzada StratifiedGroupKFold de 5 folds y 3 semillas. El notebook compara Random Forest, SVM, regresión logística, MLP y regla de velocidad.

| Métrica | Resultado guardado |
|---|---:|
| F1 infracción por frame (test) | 0.830 |
| F1 regla de velocidad por frame (test) | 0.855 |
| F1 MLP por pasada (test) | 0.913 |
| F1 MLP por frame (CV) | 0.806 ± 0.007 |
| F1 MLP por pasada (CV) | 0.865 ± 0.005 |

No afirmar que la red supera todas las alternativas. La evaluación por pasada usa una racha de predicciones, que aproxima el disparo de asistencia. El código de Simulink mantiene contadores, estados de atención y latch; los 10/5/10 pasos nominales representan 0.33/0.17/0.33 s a 30 Hz, no necesariamente frames de cámara nuevos.
<figure class="q-evidence"><a href="{{ '/assets/modulos/figuras/senales-curvas.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/modulos/figuras/senales-curvas.png' | relative_url }}" alt="Curvas de entrenamiento de la red neuronal"></a><figcaption>Curvas de entrenamiento de la red neuronal · Seleccionar para ampliar.</figcaption></figure>
<figure class="q-evidence"><a href="{{ '/assets/modulos/figuras/senales-confusion.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/modulos/figuras/senales-confusion.png' | relative_url }}" alt="Matriz de confusión por frame del conjunto test"></a><figcaption>Matriz de confusión por frame del conjunto test · Seleccionar para ampliar.</figcaption></figure>
<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/04-adas-final.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/04-adas-final.png' | relative_url }}" alt="Predictores y conexión al gestor de maniobras en ADAS FINAL"></a><figcaption>Predictores y conexión al gestor de maniobras en ADAS FINAL · Seleccionar para ampliar.</figcaption></figure>

## Código y datos
[Notebook completo de entrenamiento]({{ '/assets/modulos/notebooks/predictor-senalamientos.ipynb' | relative_url }}) · [Dataset y exportación]({{ '/docs/datos-y-deteccion.html' | relative_url }}) · [Control longitudinal]({{ '/docs/control.html' | relative_url }})

---
[Arquitectura general e inventario del SLX]({{ '/docs/arquitectura.html' | relative_url }}) · [Interfaces y código fuente]({{ '/docs/interfaces.html' | relative_url }})
