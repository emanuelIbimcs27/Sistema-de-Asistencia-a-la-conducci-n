---
layout: default
title: Traffic light violation prediction
lang: en
nav_exclude: true
search_exclude: true
has_toc: false
permalink: /en/docs/traffic-light-prediction/
---

# Traffic light violation prediction

<div class="adas-translation-note"><strong>English edition — initial release.</strong> This page is an English technical overview. The complete chapter, detailed equations, tables and source commentary remain available in Spanish. Shared figures, videos, code and embedded tools retain their original language. <a href="{{ '/docs/predictor-semaforos.html' | relative_url }}">Read the original Spanish page.</a></div>



A separate predictor handles the changing states of traffic lights and the temporal evolution of driving behavior.

## Features

The relative model uses 13 features derived from observations including distance, speed, accelerator input and temporal behavior. Training compares absolute and relative feature representations.

## Baseline and results

The saved pass-level cross-validation results include macro F1 = 0.860 for the reference rule and 0.789 for the selected relative neural network. This comparison is retained rather than claiming that the neural model always outperforms simpler rules.

## Integration

The MATLAB predictor supplies a flag, probability, observed color and distance. The maneuver manager handles the actual intervention and related alerts.


## Related resources

- [MATLAB predictor]({{ '/assets/arquitectura/matlab/ADAS_RNA_semaforos.m' | relative_url }})
- [Training notebook]({{ '/assets/modulos/notebooks/predictor-semaforos.ipynb' | relative_url }})
