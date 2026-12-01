---
layout: default
title: Data and training
lang: en
nav_exclude: true
search_exclude: true
has_toc: false
permalink: /en/docs/data-training/
---

# Data and training

<div class="adas-translation-note"><strong>English edition — initial release.</strong> This page is an English technical overview. The complete chapter, detailed equations, tables and source commentary remain available in Spanish. Shared figures, videos, code and embedded tools retain their original language. <a href="{{ '/docs/datos-y-deteccion.html' | relative_url }}">Read the original Spanish page.</a></div>



The project uses visual training data and time-series driving records for separate learning tasks.

## Visual dataset

The YOLOv8 notebook records 3,408 images: 2,388 training, 681 validation and 339 test images, distributed among nine classes. The notebook reports its own saved metrics and export workflow.

## Behavior datasets

MAT records exported to CSV support training of the sign and traffic-light predictors. Features use distance, speed, pedal and temporal context. Frame observations within a pass are correlated; grouping is important to avoid train/test leakage.

## Reproducibility

The notebooks, data link and evaluation figures are provided separately. Exact replication requires the original datasets, trained weights and compatible dependencies.


## Related resources

- [YOLOv8 notebook]({{ '/assets/modulos/notebooks/deteccion-yolov8.ipynb' | relative_url }})
- [Traffic-sign predictor notebook]({{ '/assets/modulos/notebooks/predictor-senalamientos.ipynb' | relative_url }})
- [Traffic-light predictor notebook]({{ '/assets/modulos/notebooks/predictor-semaforos.ipynb' | relative_url }})
