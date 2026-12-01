---
layout: default
title: Longitudinal and lateral control
lang: en
nav_exclude: true
search_exclude: true
has_toc: false
permalink: /en/docs/control/
---

# Longitudinal and lateral control

<div class="adas-translation-note"><strong>English edition — initial release.</strong> This page is an English technical overview. The complete chapter, detailed equations, tables and source commentary remain available in Spanish. Shared figures, videos, code and embedded tools retain their original language. <a href="{{ '/docs/control.html' | relative_url }}">Read the original Spanish page.</a></div>



The control architecture restricts driver-requested traction when necessary and progressively shares steering authority.

## Longitudinal maneuver manager

Neural predictions and traffic-element states are converted into maneuver requests; the downstream speed limiter restricts the available positive throttle instead of acting as an autonomous cruise controller.

## PI speed limiter

The reference is set from the detected speed sign. The proportional and integral terms operate on the difference between the reference (with a preventive margin) and measured speed. The integral and output are bounded; the final command does not exceed the incoming positive throttle.

## Modified Stanley controller

The lateral law combines curvature feed-forward, heading and cross-track errors with a speed-dependent correction. A bounded weight blends the driver steering command and controller output. The inspected final input is VICON pose, not the EKF estimate.

## Physical actuation

Mode switches feed basicQCarIO1, which handles motor commands, direction and vehicle lights. A mode value alone is not evidence of certified autonomous driving.


## Related resources

- [PI source]({{ '/assets/arquitectura/matlab/limitador_velocidad_adas_qcar1.m' | relative_url }})
- [Stanley source]({{ '/assets/arquitectura/matlab/adas_carril.m' | relative_url }})
- [Maneuver manager]({{ '/assets/arquitectura/matlab/adas_throttle_rna.m' | relative_url }})
