---
layout: default
title: Simulink architecture
lang: en
nav_exclude: true
search_exclude: true
has_toc: false
permalink: /en/docs/architecture/
---

# Simulink architecture

<div class="adas-translation-note"><strong>English edition — initial release.</strong> This page is an English technical overview. The complete chapter, detailed equations, tables and source commentary remain available in Spanish. Shared figures, videos, code and embedded tools retain their original language. <a href="{{ '/docs/arquitectura.html' | relative_url }}">Read the original Spanish page.</a></div>



A distributed perception–decision–control architecture connects the RGB-D camera, driver inputs, localization branches, predictors and physical actuators.

## Control path

The RGB image is processed by the ONNX detector. Depth is appended to the detection matrix (7 × 10). Two neural predictors feed a maneuver manager; its traction command is passed to a PI speed limiter. A separate lateral controller uses VICON pose and a directed lane map.

## Mode selection and timing

Switch blocks select manual or assisted throttle, steering and brake lights using modo_final > 0.5. The nominal control step is 1/30 s, not necessarily the frequency of every external service.

## Estimation and logging

Wheel/gyro and ICP measurements feed the EKF branch. VICON is also used directly for lateral assistance in the inspected model. The final SLX revision (6) has a dedicated traffic-light logging branch enabled; other development branches are not necessarily active.

![Architecture diagram (original Spanish labels)]({{ '/assets/arquitectura/diagramas/arquitectura-general.svg' | relative_url }})


## Related resources

- [Download Simulink model]({{ '/assets/arquitectura/descargas/QCar1_hardware_deteciones4_v6.slx' | relative_url }})
- [Download MATLAB and Python source]({{ '/assets/arquitectura/descargas/codigo-arquitectura.zip' | relative_url }})
