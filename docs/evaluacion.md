---
layout: default
title: "Pruebas, resultados y límites"
nav_order: 80
parent: "Reporte"
---

# Pruebas, resultados y límites
## Protocolo experimental

<figure><a href="{{ '/assets/adas-v2/protocolo.jpg' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/protocolo.jpg' | relative_url }}" alt="Reglas de evaluación y casos A/B/C, lámina 35"></a><figcaption>Reglas de evaluación y casos A/B/C, lámina 35 · Presentación final del proyecto. Seleccionar para ampliar.</figcaption></figure>

| Caso | Vueltas | Condición |
|---|---:|---|
| A | 20 | Conductor infractor, sin intervención |
| B | 20 | Conductor infractor, con intervención |
| C | 10 | Conductor que respeta, sistema activo |
VICON y los datos de detección se usan como referencia de eventos. La presentación define alto respetado si se detiene al menos 0.5 s cerca del poste (≤2 m), aunque la maniobra de control pretende 2 s; ceda/glorieta se evalúan por paso a ≤0.556 m/s; velocidad por exceso continuo >0.3 s; rojo al cruzar línea; invasión de carril ≥0.1 s en T1–T3. Las reglas son criterios de laboratorio y no equivalen a la totalidad del reglamento.

## Instrumentación para validación
<figure class="q-evidence"><a href="{{ '/assets/capturas/06-registro-semaforos.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/06-registro-semaforos.png' | relative_url }}" alt="Captura 06 · Registro dedicado a semáforos"></a><figcaption><strong>Captura 06 · Registro dedicado a semáforos.</strong> El Mux reúne tiempo, pose VICON, velocidad, pedal, motorCMD, modo, bandera/probabilidad/color/distancia del semáforo, estado de infracción, thr_rna, alerta y guion1. Los valores se convierten a double antes de Host Disk. guion1 aparece en 0; se configura según el caso de prueba. Seleccionar para ampliar.</figcaption></figure>
<figure class="q-evidence"><a href="{{ '/assets/capturas/07-registro-validacion.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/capturas/07-registro-validacion.png' | relative_url }}" alt="Captura 07 · Registro general de validación"></a><figcaption><strong>Captura 07 · Registro general de validación.</strong> La rama agrupa señales de conducción, predicción, carril, límites de velocidad y batería, además de guion. El aspecto atenuado de la captura exige confirmar que esta rama está habilitada en cada ejecución. No equivale a verificar que se escribió un archivo MAT. Seleccionar para ampliar.</figcaption></figure>

Los registros de evaluación (Host Disk) son distintos del formato de exportación de datasets de detección. Verificar número y orden de columnas antes de procesar un MAT.

## Resultados reportados
<div class="q-grid"><div class="q-tile"><span class="q-stat">20/20 → 0/16</span><span class="q-label">Infracciones de alto, denominadores distintos</span></div><div class="q-tile"><span class="q-stat">20/20 → 3/20</span><span class="q-label">Cruces en rojo</span></div><div class="q-tile"><span class="q-stat">0.865 ± .005</span><span class="q-label">F1 red de señalamientos</span></div><div class="q-tile"><span class="q-stat">0.789 ± .023</span><span class="q-label">F1 macro red de semáforo</span></div></div>
La lámina 38 registra una intervención innecesaria de 50 oportunidades en conductor correcto. No debe interpretarse como una intervención de 50 vueltas. No se proporcionaron aquí registros MAT de evaluación ni datos crudos para recalcular métricas. El alto tiene 16 oportunidades válidas en B, frente a 20 en A; documentar exclusiones antes de comparar tasas y no atribuir las cuatro faltantes a éxitos.

| Meta | Resultado reportado | Interpretación |
|---|---|---|
| mAP50 ≥0.90 | 0.991 diapositiva; 0.985 test notebook | Cumple en ambos registros, versiones distintas |
| F1 ≥0.90 | 0.865 / 0.789 | No cumple meta global |
| Reducción ≥50% | alto y rojo mejoran | Evidencia parcial; no generalizar a todas las infracciones |
| Latencia ≤200 ms | no consta medición global en fuente final | Pendiente contrastar |
| RMSE ≤5 cm / cero cruces | gráfica sin datos numéricos suficientes aquí | Pendiente verificar |


<figure><a href="{{ '/assets/adas-v2/prueba.jpg' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/prueba.jpg' | relative_url }}" alt="Evidencia cualitativa, lámina 37"></a><figcaption>Evidencia cualitativa, lámina 37 · Presentación final del proyecto. Seleccionar para ampliar.</figcaption></figure>

<figure><a href="{{ '/assets/adas-v2/resultados.jpg' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/resultados.jpg' | relative_url }}" alt="Resultados y limitaciones, lámina 38"></a><figcaption>Resultados y limitaciones, lámina 38 · Presentación final del proyecto. Seleccionar para ampliar.</figcaption></figure>

## Limitaciones y trabajo futuro
Un conductor, pista sin tráfico real, datos de semáforo de pocas vueltas, errores de clasificación y pérdida de señales en curvas. Se necesita ampliar participantes, escenarios intermedios y sesiones; verificar el EKF en lazo lateral, robustecer detección temporal y confirmar maniobras. La voz requiere reducir acciones contrarias antes de depender de ella. No inferir reducción de accidentes ni eficacia para toda CDMX.

## Demostración del sistema
<div class="q-video"><iframe src="https://www.youtube-nocookie.com/embed/4b0sfSXmBo4" title="Demostración completa del sistema ADAS QCar 1" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>
<p class="q-media-caption">Demostración completa del sistema. <a href="https://youtu.be/4b0sfSXmBo4" target="_blank" rel="noopener">Ver en YouTube</a>.</p>

Las pruebas por subsistema y el recorrido original se concentran en [Evidencias experimentales]({{ '/docs/evidencias.html' | relative_url }}).
