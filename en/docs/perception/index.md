---
layout: default
title: Camera-based perception
lang: en
nav_exclude: true
search_exclude: true
has_toc: false
permalink: /en/docs/perception/
---

# Camera-based perception

<div class="adas-translation-note"><strong>English edition — initial release.</strong> This page is an English technical overview. The complete chapter, detailed equations, tables and source commentary remain available in Spanish. Shared figures, videos, code and embedded tools retain their original language. <a href="{{ '/docs/percepcion.html' | relative_url }}">Read the original Spanish page.</a></div>



RGB-D perception combines learned traffic-element detection with depth-based distance estimation.

## Image pipeline

The RGB frame is compressed and exchanged through TCP. Python preprocesses it for YOLOv8 inference with ONNX Runtime, then applies confidence filtering and non-maximum suppression. The MATLAB depth-processing block combines detections with depth and camera calibration parameters.

## Detection representation

The final matrix has seven rows and up to ten object columns. Class, confidence, bounding box and distance information are consumed by the predictors and speed limiter. The deployed ONNX class order and output dimensions must be verified against the training notebook.

## Evaluation

The saved test notebook reports mAP50 = 0.985, precision = 0.977 and recall = 0.975. These are detector test metrics, not physical intervention rates.

<div class="q-media"><video controls playsinline preload="none" aria-label="Traffic element recognition"><source src="{{ '/assets/videos/deteccion-senales.mp4' | relative_url }}" type="video/mp4">Your browser does not support HTML5 video.</video><p>Traffic element recognition</p></div>

## Related resources

- [Python inference server]({{ '/assets/arquitectura/python/servidor_qcar_best2_jpeg.py' | relative_url }})
- [Training notebook]({{ '/assets/modulos/notebooks/deteccion-yolov8.ipynb' | relative_url }})
