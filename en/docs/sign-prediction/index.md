---
layout: default
title: Traffic sign violation prediction
lang: en
nav_exclude: true
search_exclude: true
has_toc: false
permalink: /en/docs/sign-prediction/
---

# Traffic sign violation prediction

<div class="adas-translation-note"><strong>English edition — initial release.</strong> This page is an English technical overview. The complete chapter, detailed equations, tables and source commentary remain available in Spanish. Shared figures, videos, code and embedded tools retain their original language. <a href="{{ '/docs/predictor-senales.html' | relative_url }}">Read the original Spanish page.</a></div>



A neural classifier estimates the risk of a traffic-sign violation from observable driving variables, rather than directly reading a driver’s intentions.

## Features and model

The saved notebook selects 12 features and uses a multilayer perceptron with 32 and 16 hidden units, ReLU activations and sigmoid output. The training pipeline includes grouping by pass, feature selection and normalization.

## Evaluation

The saved results include F1 = 0.913 for the held-out pass-level test and 0.865 for pass-level cross-validation. The two measures describe different evaluation settings.

## Simulink deployment

The MATLAB Function receives detections, speed and throttle, evaluates the learned model and provides flags, probability and signal context to the maneuver manager.


## Related resources

- [MATLAB predictor]({{ '/assets/arquitectura/matlab/ADAS_RNA_senalamientos.m' | relative_url }})
- [Training notebook]({{ '/assets/modulos/notebooks/predictor-senalamientos.ipynb' | relative_url }})
