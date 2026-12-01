---
layout: default
title: "Localización y mapa de la pista"
nav_order: 31
parent: "Documentación"
---

<style>
.mod-hero{background:linear-gradient(125deg,#173842,#28616b);color:#fff;padding:1.35rem 1.55rem;border-radius:12px;margin:1rem 0 1.5rem}.mod-hero h1{color:#fff!important;margin:.25rem 0 .5rem}.mod-hero p{color:#e5f1f2;margin:.25rem 0}.mod-eq{overflow-x:auto;border-left:3px solid #82a9ad;background:#f5f9fa;color:#173c44;padding:.55rem .8rem;margin:.9rem 0;border-radius:4px}.arch-note,.arch-warn{padding:.8rem 1rem;border-left:3px solid #82a9ad;background:#eef5f5;margin:1rem 0;color:#173c44}.arch-warn{border-color:#bd8752;background:#fff6e8}.mod-steps{display:grid;gap:.5rem;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));margin:1rem 0}.mod-steps div{border:1px solid #c7dadd;background:#f4f9f9;border-radius:8px;padding:.7rem}.mod-steps strong{display:block;color:#28616b}
</style>
<script>
window.MathJax = window.MathJax || {tex:{inlineMath:[['\\(','\\)']],displayMath:[['\\[','\\]']]},options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']}};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>

<div class="mod-hero"><p class="q-kicker" style="color:#b8e0df">DOCUMENTACIÓN TÉCNICA · QCAR 1</p><h1>Localización y mapa de la pista</h1><p>Captura de pose absoluta, representación de carriles y referencias geométricas.</p></div>

## VICON y mapa dirigido

`vicon.py` obtiene la pose del objeto configurado mediante VICON DataStream SDK, convierte milímetros a metros y corrige el rumbo. Simulink recibe tres doubles en TCP 18001, publica `x_VICON`, `y_VICON`, `theta_VICON` y `new_POSE`, y retransmite la pose al comparador por 18004 cuando hay dato nuevo. `qcar_map2.py` construye el grafo dirigido a partir de recorridos de la pista y exporta CSV y JSON. El script `cargar_mapa_qcar.m` prepara `MAPA_QCAR` de N × 5, con columnas x, y, θ, curvatura y distancia a bifurcación, y `MAPA_EDGES` con origen, destino y longitud. `GRAFO2` utiliza la primera matriz como constante para el control lateral.

Código: [vicon.py]({{ '/assets/arquitectura/python/vicon.py' | relative_url }}) · [qcar_map2.py]({{ '/assets/arquitectura/python/qcar_map2.py' | relative_url }}) · [cargar_mapa_qcar.m]({{ '/assets/arquitectura/matlab/cargar_mapa_qcar.m' | relative_url }}).

## Sistema de coordenadas y adquisición
VICON DataStream SDK conecta a `localhost:801`; el sujeto y segmento configurados son `Qcar2` (nombre en Tracker, no una afirmación de que la plataforma física cambió). El programa valida el objeto, descarta mediciones ocluidas o no finitas, convierte milímetros a metros, aplica el offset angular calibrado y publica a 30 Hz nominales. El ángulo cero corresponde a +Y, positivo hacia la izquierda. La pose es una medición externa, no una trayectoria planificada. El servicio de mapeo recibe esa pose retransmitida por Simulink (18004), no imágenes.

## Construcción del grafo a partir de recorridos
Se conduce centrado por todos los carriles en el sentido permitido. La tecla P separa segmentos al pausar y reanudar; Q termina y construye el mapa. Se remuestrea la trayectoria cada 0.05 m, se corta cuando hay salto superior a 0.30 m, se fusionan nodos cercanos con rumbo compatible y se conectan aristas dirigidas. El radio de fusión es 0.12 m y la diferencia angular máxima 30°. El suavizado refina tramos; evita tratar intersecciones como una única curva.

| Parámetro | Valor |
|---|---:|
| Ancho del carril | 0.36 m |
| Ancho del QCar | 0.21 m |
| Paso de nodos | 0.05 m |
| Radio de fusión | 0.12 m |
| Límite de curvatura | 3 m⁻¹ |

Para cada nodo, el rumbo se calcula de la tangente de la trayectoria y se convierte a la convención del coche. La curvatura se estima por diferencia angular de vecinos dividida por distancia recorrida (previo y siguiente cuando son únicos):

<div class="mod-eq">\[\kappa_i\approx\frac{\operatorname{wrap}(h_b-h_a)}{\|p_i-p_a\|+\|p_b-p_i\|}\]</div>

Para la distancia al cruce, los nodos con más de un predecesor o sucesor son fuentes de distancia cero. Dijkstra multifuente sobre vecinos en ambos sentidos calcula la distancia acumulada más corta hasta una unión o bifurcación. Esto permite al control lateral ampliar tolerancias cerca de cruces, no planificar rutas globales.

## Archivos y formato
| Archivo | Columnas / contenido |
|---|---|
| `qcar_map_raw_<fecha>.csv` | t, x, y, theta, segmento |
| `qcar_map.json` | Parámetros, nodos y aristas |
| `qcar_map_nodos.csv` | id, x, y, theta, kappa, d_cruce, pasadas |
| `qcar_map_edges.csv` | origen, destino, longitud |

`cargar_mapa_qcar.m` lee ambos CSV, exige curvatura y distancia al cruce, y suma 1 a los identificadores de las aristas para MATLAB. La constante `GRAFO2` utiliza MAPA_QCAR, no MAPA_EDGES. El mapa final no se adjuntó, por lo que debe cargarse el del circuito real.

## Reproducción
```bash
python qcar_map2.py
python qcar_map2.py --reprocesar qcar_map_raw_FECHA.csv
```
Ejecutar `cargar_mapa_qcar.m` en MATLAB desde la carpeta de los CSV antes de iniciar el modelo. No arrancar al mismo tiempo `qcar_map2.py` y `comparar_odometrias.py` en la misma IP/puerto 18004: ambos abren ese servidor.

## Evidencia física
<figure class="q-evidence"><a href="{{ '/assets/adas-v2/pista-anotada.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/adas-v2/pista-anotada.png' | relative_url }}" alt="Fotografía real anotada de la pista y distribución de señalamientos"></a><figcaption>Fotografía real anotada de la pista y distribución de señalamientos · Seleccionar para ampliar.</figcaption></figure>
<figure class="q-evidence"><a href="{{ '/assets/arquitectura/capturas/05-adas-carril.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/arquitectura/capturas/05-adas-carril.png' | relative_url }}" alt="Entrada GRAFO2 y pose VICON en la asistencia lateral"></a><figcaption>Entrada GRAFO2 y pose VICON en la asistencia lateral · Seleccionar para ampliar.</figcaption></figure>

---
[Arquitectura general e inventario del SLX]({{ '/docs/arquitectura.html' | relative_url }}) · [Interfaces y código fuente]({{ '/docs/interfaces.html' | relative_url }})
