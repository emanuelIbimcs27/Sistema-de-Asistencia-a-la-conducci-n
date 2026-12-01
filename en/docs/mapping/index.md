---
layout: default
title: Localization and track mapping
lang: en
nav_exclude: true
search_exclude: true
has_toc: false
permalink: /en/docs/mapping/
---

# Localization and track mapping

<div class="adas-translation-note"><strong>English edition — initial release.</strong> This page is an English technical overview. The complete chapter, detailed equations, tables and source commentary remain available in Spanish. Shared figures, videos, code and embedded tools retain their original language. <a href="{{ '/docs/localizacion-mapa.html' | relative_url }}">Read the original Spanish page.</a></div>



VICON optical tracking and a directed graph provide a spatial representation of the experimental lane network.

## Optical tracking

VICON DataStream SDK supplies the tracked vehicle pose. Coordinate transformations, angle conventions, units and frame alignment must be consistent across Python, MATLAB and the map.

## Graph representation

Nodes represent sampled lane positions and orientations; directed edges preserve travel direction and branch connectivity. Curvature and distances to junctions support selection of a reference compatible with the driver’s motion.

## Workflow

qcar_map2.py creates the graph and exports files. cargar_mapa_qcar.m imports the CSV data into the MATLAB workspace as MAPA_QCAR, used by the lateral controller.


## Related resources

- [Mapping script]({{ '/assets/arquitectura/python/qcar_map2.py' | relative_url }})
- [MATLAB map loader]({{ '/assets/arquitectura/matlab/cargar_mapa_qcar.m' | relative_url }})
