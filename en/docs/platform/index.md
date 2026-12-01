---
layout: default
title: Experimental platform and testbed
lang: en
nav_exclude: true
search_exclude: true
has_toc: false
permalink: /en/docs/platform/
---

# Experimental platform and testbed

<div class="adas-translation-note"><strong>English edition — initial release.</strong> This page is an English technical overview. The complete chapter, detailed equations, tables and source commentary remain available in Spanish. Shared figures, videos, code and embedded tools retain their original language. <a href="{{ '/docs/pista.html' | relative_url }}">Read the original Spanish page.</a></div>



The project uses a first-generation Quanser QCar at 1:10 scale and a controlled urban testbed. The steering wheel and pedals provide human input, and Simulink/QUARC connects the sensing and actuation layers.

## Vehicle hardware

The QCar includes an RGB-D camera, 2D LiDAR, an inertial measurement unit, motor encoder, steering servo, traction motor, lights and onboard computing. The camera provides object recognition and range information; the encoder and gyroscope support odometry; LiDAR supplies scan geometry.

## Experimental infrastructure

The track contains one STOP sign, two yield signs, one roundabout, 20 and 50 km/h speed signs, and four configurable traffic lights. Sign components were modeled in Autodesk Inventor. Four ESP32 devices and a Flask web panel provide independent light sequences over the laboratory Wi-Fi network. The ADAS observes the lights visually, rather than receiving their commands directly.

## Interactive vehicle model

The 3D explorer contains 26 selectable components, with an exploded view and isolation controls. Its geometry is illustrative, not official manufacturer CAD.

![Annotated experimental track (original Spanish labels)]({{ '/assets/pista/pista-anotada.png' | relative_url }})


## Related resources

- [QCar 3D explorer]({{ '/en/docs/qcar-3d/' | relative_url }})
- [Download CAD library]({{ '/assets/pista/descargas/modelos-cad.zip' | relative_url }})
- [Download traffic-light controller]({{ '/assets/pista/descargas/control-semaforos.zip' | relative_url }})
