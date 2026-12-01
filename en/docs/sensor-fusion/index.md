---
layout: default
title: Sensor fusion in Simulink
lang: en
nav_exclude: true
search_exclude: true
has_toc: false
permalink: /en/docs/sensor-fusion/
---

# Sensor fusion in Simulink

<div class="adas-translation-note"><strong>English edition — initial release.</strong> This page is an English technical overview. The complete chapter, detailed equations, tables and source commentary remain available in Spanish. Shared figures, videos, code and embedded tools retain their original language. <a href="{{ '/docs/localizacion.html' | relative_url }}">Read the original Spanish page.</a></div>



The localization branch compares wheel/gyro odometry, LiDAR scan matching, VICON tracking and an extended Kalman filter.

## Wheel and inertial odometry

Encoder increments are converted to traveled distance. Gyroscope integration and bias correction estimate heading; the integrated planar pose accumulates drift over time.

## LiDAR and robust ICP

Point-to-line ICP estimates relative motion between scans. Huber loss reduces the influence of large residuals; it does not eliminate all incorrect matches.

## Extended Kalman filter

The implementation uses pose clones to associate relative ICP measurements with earlier states. In the inspected revision, the yaw input uses wheel/gyro integrated heading by design. VICON is an external comparison reference and also feeds the separate lateral-control branch.

## Scope

Visual RGB-D odometry was investigated but is disabled in the inspected final wiring.

<div class="q-media"><video controls playsinline preload="none" aria-label="Four localization trajectories"><source src="{{ '/assets/videos/cuatro-trayectorias.mp4' | relative_url }}" type="video/mp4">Your browser does not support HTML5 video.</video><p>Four localization trajectories</p></div>
<div class="q-media"><video controls playsinline preload="none" aria-label="Superimposed trajectories"><source src="{{ '/assets/videos/trayectorias-superpuestas.mp4' | relative_url }}" type="video/mp4">Your browser does not support HTML5 video.</video><p>Superimposed trajectories</p></div>

## Related resources

- [LiDAR odometry script]({{ '/assets/arquitectura/python/lidar_odometry.py' | relative_url }})
- [EKF MATLAB function]({{ '/assets/arquitectura/matlab/ekf_fusion.m' | relative_url }})
- [Trajectory comparison]({{ '/assets/arquitectura/python/comparar_odometrias.py' | relative_url }})
