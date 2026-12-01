---
layout: default
title: "Predicción en semáforos"
nav_order: 52
parent: "Documentación"
---

<style>
.mod-hero{background:linear-gradient(125deg,#173842,#28616b);color:#fff;padding:1.35rem 1.55rem;border-radius:12px;margin:1rem 0 1.5rem}.mod-hero h1{color:#fff!important;margin:.25rem 0 .5rem}.mod-hero p{color:#e5f1f2;margin:.25rem 0}.mod-eq{overflow-x:auto;border-left:3px solid #82a9ad;background:#f5f9fa;color:#173c44;padding:.55rem .8rem;margin:.9rem 0;border-radius:4px}.arch-note,.arch-warn{padding:.8rem 1rem;border-left:3px solid #82a9ad;background:#eef5f5;margin:1rem 0;color:#173c44}.arch-warn{border-color:#bd8752;background:#fff6e8}.mod-steps{display:grid;gap:.5rem;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));margin:1rem 0}.mod-steps div{border:1px solid #c7dadd;background:#f4f9f9;border-radius:8px;padding:.7rem}.mod-steps strong{display:block;color:#28616b}
</style>
<script>
window.MathJax = window.MathJax || {tex:{inlineMath:[['\\(','\\)']],displayMath:[['\\[','\\]']]},options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']}};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>

<div class="mod-hero"><p class="q-kicker" style="color:#b8e0df">DOCUMENTACIÓN TÉCNICA · QCAR 1</p><h1>Predicción en semáforos</h1><p>Modelo temporal de reacción al semáforo, validación agrupada y máquina de estados de intervención.</p></div>

## Predictor de semáforos

`ADAS_RNA_semaforos` procesa las clases 0 (amarillo), 2 (rojo) y 7 (verde), selecciona información temporal y calcula características relativas al comportamiento anterior a la detección. Obtiene pesos y normalización con `coder.load('modelo_semaforos.mat', ...)`, ejecuta dos capas ReLU y una salida sigmoide. Usa confianza mínima 0.5, referencia previa de 60 pasos, pérdida de detección durante 45 pasos para nueva pasada y 15 pasos consecutivos con probabilidad superior a 0.5 para activar la intervención. La distancia de cruce programada es 2.2 m. Los archivos MAT del modelo no se adjuntaron; deben recuperarse del entrenamiento para compilar.

Código: [ADAS_RNA_semaforos (.m)]({{ '/assets/arquitectura/matlab/ADAS_RNA_semaforos.m' | relative_url }}). La copia alternativa [ADAS_RNA_semaforos (.m)]({{ '/assets/arquitectura/matlab/ADAS_RNA_semaforos_alternativa.m' | relative_url }}) está comentada en la raíz.

## Hipótesis y datos
El notebook utiliza dos vueltas de conducción manual, una nominalmente respetando los semáforos y otra sin respetarlos. Las etiquetas se asignan por pasada: infracción si no se detiene y el color en el último medio segundo antes del cruce es rojo o amarillo; se considera respetada si se detiene o cruza verde. El umbral de detención es 0.10 m/s. Contabilizar amarillo como infracción es una convención del experimento, no una interpretación universal de la ley.

Se selecciona un semáforo válido por muestra, se sostiene la distancia hasta 15 pasos y se separan pasadas tras más de 45 pasos de ausencia. Se descarta reversa y se usan los datos anteriores a detenerse. La referencia de conducta se calcula con 60 muestras previas a la aparición (2 s). Las variables relativas permiten comparar la reacción con la velocidad/pedal de aproximación, en vez de caracterizar a todo conductor rápido como infractor.

## Características y red neuronal
| Grupo | Variables |
|---|---|
| Color | es_rojo, es_amarillo, es_verde |
| Geometría | dist, ancho, alto |
| Dinámica | dthr_1s, dvel_05, dvel_1s |
| Tiempo | t_visto, t_color |
| Relativas | dvel_ref, dthr_ref |

La configuración B_relativas suma 13 variables. A_absolutas agrega velocidad, throttle y media de 0.5 s. En Simulink se aplica el orden B y `coder.load` obtiene pesos y normalización. La referencia de velocidad se resta de la velocidad actual; en el pedal se resta de la media de 0.5 s. MLP 13→32→16→1, Adam (0.001), ReLU, sigmoide, entropía cruzada y balance de clases:

<div class="mod-eq">\[z_j=(x_j-\mu_j)/\sigma_j\]</div>

<div class="mod-eq">\[h_1=\max(0,zW_1+b_1),\quad h_2=\max(0,h_1W_2+b_2),\quad p=\frac{1}{1+e^{-(h_2W_3+b_3)}}\]</div>

<div class="mod-eq">\[\mathcal L=-\frac1N\sum_i w_{y_i}[y_i\ln p_i+(1-y_i)\ln(1-p_i)]\]</div>
<figure class="q-evidence"><a href="{{ '/assets/modulos/figuras/semaforos-conducta.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/modulos/figuras/semaforos-conducta.png' | relative_url }}" alt="Comparación de comportamiento antes del semáforo, salida del notebook"></a><figcaption>Comparación de comportamiento antes del semáforo, salida del notebook · Seleccionar para ampliar.</figcaption></figure>

## Resultados y selección
Validación cruzada agrupada por pasada, tres semillas. Se registra F1 macro (media de F1 de ambas clases), no F1 de una sola clase. Los valores almacenados fueron:

| Modelo | F1 macro por pasada |
|---|---:|
| Random Forest A_absolutas | 0.832 ± 0.011 |
| MLP A_absolutas | 0.803 ± 0.026 |
| Random Forest B_relativas | 0.816 ± 0.029 |
| MLP B_relativas (seleccionado) | 0.789 ± 0.023 |
| Regla dvel_ref | 0.860 ± 0.018 |

El modelo seleccionado no es el mejor según esa métrica; su inclusión responde al objetivo de desplegar y estudiar una red. En la primera repetición, 79 pasadas, la clasificación guardada obtiene accuracy 0.772 y F1 macro 0.766. La anticipación media reportada es 1.43 s antes de perder de vista el semáforo en infracciones detectadas; no equivale a tiempo antes de cruzar la línea ni a latencia del sistema. No extrapolar a nuevos conductores o pistas sin ensayos separados.
<figure class="q-evidence"><a href="{{ '/assets/modulos/figuras/semaforos-confusion.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/modulos/figuras/semaforos-confusion.png' | relative_url }}" alt="Matriz por pasada de la primera repetición de validación cruzada"></a><figcaption>Matriz por pasada de la primera repetición de validación cruzada · Seleccionar para ampliar.</figcaption></figure>

## Máquina de estados desplegada
| Estado interno | Transición |
|---:|---|
| 0 | Sin pasada activa, ausencia >45 pasos |
| 1 | Vigilancia |
| 2 | Riesgo confirmado tras 15 predicciones con p>0.5 |
| 3 | Se detecta verde después de intervención |
| 4 | Cruce, distancia válida menor a 2.2 m mientras vigila |

En verde fuerza probabilidad cero. `flag_sem` vale 1 únicamente en estado 2. La distancia de 2.2 m es calibración de la ubicación física del semáforo con respecto a la línea, no distancia de frenado universal. El gestor posterior prioriza alto, semáforo, ceda y glorieta; el PI limita la tracción resultante. Se debe disponer de `modelo_semaforos.mat` con W1,b1,W2,b2,W3,b3,mu,sigma para compilar; no está incluido.
<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/06-registro-semaforos.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/06-registro-semaforos.png' | relative_url }}" alt="Registro dedicado a la validación de semáforos"></a><figcaption>Registro dedicado a la validación de semáforos · Seleccionar para ampliar.</figcaption></figure>

## Código y datos
[Notebook completo de entrenamiento]({{ '/assets/modulos/notebooks/predictor-semaforos.ipynb' | relative_url }}) · [Dataset y registro]({{ '/docs/datos-y-deteccion.html' | relative_url }}) · [Gestor de maniobras y PI]({{ '/docs/control.html' | relative_url }})

---
[Arquitectura general e inventario del SLX]({{ '/docs/arquitectura.html' | relative_url }}) · [Interfaces y código fuente]({{ '/docs/interfaces.html' | relative_url }})
