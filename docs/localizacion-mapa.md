---
layout: default
title: "Localización y mapa de la pista"
nav_order: 31
parent: "Documentación"
---

# Localización y mapa de la pista
## VICON
`vicon.py` corre en la PC conectada al sistema óptico. Se conecta a `localhost:801` mediante DataStream SDK, valida Subject y Segment `Qcar2` (nombre del cuerpo registrado), descarta mediciones ocluidas y convierte milímetros a metros. Calibra theta respecto a −3.1152 rad y transmite pose por TCP 18001 a Simulink, a una frecuencia objetivo de 30 Hz. Que el nombre sea Qcar2 no implica que el prototipo físico sea QCar 2.
## Mapa dirigido
`qcar_map2.py` escucha las poses retransmitidas por Simulink en 18004. Registra pasadas centradas en el carril, separa segmentos al pausar, remuestrea a 0.05 m, fusiona nodos próximos con radio 0.12 m y orientación compatible (30°) y conserva sucesores dirigidos. Los saltos de más de 0.30 m interrumpen el segmento. Calcula curvatura y distancia a cruces.

| Archivo | Contenido |
|---|---|
| qcar_map_raw_*.csv | t, x, y, theta, segmento |
| qcar_map.json | parámetros, nodos, aristas |
| qcar_map_nodos.csv | id, x, y, theta, kappa, d_cruce, pasadas |
| qcar_map_edges.csv | origen, destino, longitud |
`cargar_mapa_qcar.m` crea `MAPA_QCAR = [x,y,theta,kappa,d_cruce]` y `MAPA_EDGES = [origen+1,destino+1,longitud]` (índices MATLAB). GRAFO2 usa MAPA_QCAR como Constant; MAPA_EDGES está previsto para planeación, no evidencia un planificador activo. Ejecutar antes de compilar.

<figure><a href="{{ '/assets/adas-v2/grafo.jpg' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/grafo.jpg' | relative_url }}" alt="Mapa documentado: 867 nodos y 877 aristas, lámina 29"></a><figcaption>Mapa documentado: 867 nodos y 877 aristas, lámina 29 · Presentación final del proyecto. Seleccionar para ampliar.</figcaption></figure>

## Captura y reproceso
```bash
python qcar_map2.py
python qcar_map2.py --reprocesar qcar_map_raw_FECHA.csv
```
Pausa con P cuando se recoloca el vehículo; termina con Q. No ejecutar el comparador en la misma PC/puerto 18004 simultáneamente si ambos requieren escuchar allí. Comparar el CSV generado con la geometría de pista y revisar bifurcaciones antes de cargarlo.
